# Gold Tier AI Employee — Chrome Cookie Decryptor
# Decrypts Chrome cookies using Windows DPAPI and exports for Playwright

param()
Add-Type -AssemblyName System.Security

$ChromeBase   = "$env:LOCALAPPDATA\Google\Chrome\User Data"
$LocalState   = "$ChromeBase\Local State"
$CookieDb     = "$ChromeBase\Default\Network\Cookies"
$OutputDir    = "C:\Users\Saeed\OneDrive\Desktop\AI-Employee\Gold-AI-Employee\.claude"
$OutputFile   = "$OutputDir\decrypted_cookies.json"

Write-Host "=== Gold AI Employee — Cookie Exporter ===" -ForegroundColor Cyan

# Step 1: Get AES key from Local State
$localStateJson = Get-Content $LocalState -Raw | ConvertFrom-Json
$encKeyB64 = $localStateJson.os_crypt.encrypted_key
$encKeyBytes = [Convert]::FromBase64String($encKeyB64)
# Remove "DPAPI" prefix (first 5 bytes)
$encKeyBytes = $encKeyBytes[5..($encKeyBytes.Length-1)]
# Decrypt key using DPAPI
$aesKey = [System.Security.Cryptography.ProtectedData]::Unprotect(
    $encKeyBytes, $null,
    [System.Security.Cryptography.DataProtectionScope]::CurrentUser
)
Write-Host "AES key decrypted OK" -ForegroundColor Green

# Step 2: Copy cookie DB (Chrome must be closed)
$tmpDb = "$env:TEMP\chrome_cookies_tmp.db"
Write-Host "Closing Chrome..."
Stop-Process -Name chrome -Force -ErrorAction SilentlyContinue
Start-Sleep -Seconds 2
Copy-Item $CookieDb $tmpDb -Force
Write-Host "Cookie DB copied" -ForegroundColor Green

# Step 3: Read and decrypt cookies
Add-Type -Path "$PSScriptRoot\sqlite3.dll" -ErrorAction SilentlyContinue

# Use .NET SQLite via inline C#
$code = @"
using System;
using System.Data;
using System.Data.SQLite;
using System.Collections.Generic;

public class CookieReader {
    public static List<object[]> ReadCookies(string dbPath) {
        var result = new List<object[]>();
        using (var conn = new SQLiteConnection("Data Source=" + dbPath + ";Version=3;")) {
            conn.Open();
            var cmd = conn.CreateCommand();
            cmd.CommandText = "SELECT host_key, name, encrypted_value, path, expires_utc, is_secure, is_httponly FROM cookies WHERE host_key LIKE '%linkedin%' OR host_key LIKE '%facebook%'";
            using (var reader = cmd.ExecuteReader()) {
                while (reader.Read()) {
                    result.Add(new object[] {
                        reader.GetString(0), reader.GetString(1),
                        reader.GetValue(2), reader.GetString(3),
                        reader.GetInt64(4), reader.GetInt32(5), reader.GetInt32(6)
                    });
                }
            }
        }
        return result;
    }
}
"@

# Try loading System.Data.SQLite
$sqliteDll = @(
    "$PSScriptRoot\System.Data.SQLite.dll",
    "$env:ProgramFiles\System.Data.SQLite\System.Data.SQLite.dll"
) | Where-Object { Test-Path $_ } | Select-Object -First 1

if (-not $sqliteDll) {
    Write-Host "SQLite DLL not found — using Python fallback..." -ForegroundColor Yellow

    # Python fallback to read + decrypt
    $pyScript = @"
import sqlite3, json, struct, base64
from pathlib import Path

db = r'$tmpDb'
output = r'$OutputFile'
key = bytes($($aesKey -join ','))

def decrypt_aes_gcm(enc_bytes, key):
    try:
        if enc_bytes[:3] == b'v10' or enc_bytes[:3] == b'v11':
            from cryptography.hazmat.primitives.ciphers.aead import AESGCM
            iv = enc_bytes[3:15]
            payload = enc_bytes[15:]
            return AESGCM(key).decrypt(iv, payload, None).decode('utf-8', errors='replace')
    except Exception as e:
        return ''
    return ''

conn = sqlite3.connect(db)
conn.row_factory = sqlite3.Row
cur = conn.cursor()
cur.execute("SELECT host_key,name,encrypted_value,path,expires_utc,is_secure,is_httponly FROM cookies WHERE host_key LIKE '%linkedin%' OR host_key LIKE '%facebook%'")

cookies = []
for row in cur.fetchall():
    val = decrypt_aes_gcm(bytes(row['encrypted_value']), key)
    if val:
        cookies.append({
            'name': row['name'],
            'value': val,
            'domain': row['host_key'],
            'path': row['path'],
            'expires': row['expires_utc'] / 1000000 - 11644473600 if row['expires_utc'] > 0 else -1,
            'httpOnly': bool(row['is_httponly']),
            'secure': bool(row['is_secure']),
            'sameSite': 'Lax'
        })

conn.close()
Path(output).parent.mkdir(parents=True, exist_ok=True)
Path(output).write_text(json.dumps({'cookies': cookies}, indent=2))
print(f'Exported {len(cookies)} cookies')
"@

    $pyScript | Out-File "$env:TEMP\export_cookies.py" -Encoding UTF8

    # Pass AES key as env var and run Python
    $keyBase64 = [Convert]::ToBase64String($aesKey)

    $pyScript2 = @"
import sqlite3, json, base64, os
from pathlib import Path

db = r'$tmpDb'
output = r'$OutputFile'
key = base64.b64decode('$keyBase64')

def decrypt_aes_gcm(enc_bytes, key):
    try:
        if len(enc_bytes) > 15 and enc_bytes[:3] in (b'v10', b'v11'):
            from cryptography.hazmat.primitives.ciphers.aead import AESGCM
            iv = enc_bytes[3:15]
            payload = enc_bytes[15:]
            return AESGCM(key).decrypt(iv, payload, None).decode('utf-8', errors='replace')
    except Exception as e:
        pass
    return ''

conn = sqlite3.connect(db)
conn.row_factory = sqlite3.Row
cur = conn.cursor()
cur.execute(\"SELECT host_key,name,encrypted_value,path,expires_utc,is_secure,is_httponly FROM cookies WHERE host_key LIKE '%linkedin%' OR host_key LIKE '%facebook%'\")

cookies = []
for row in cur.fetchall():
    val = decrypt_aes_gcm(bytes(row['encrypted_value']), key)
    if val:
        cookies.append({
            'name': row['name'],
            'value': val,
            'domain': row['host_key'],
            'path': row['path'],
            'expires': row['expires_utc'] / 1000000 - 11644473600 if row['expires_utc'] > 0 else -1,
            'httpOnly': bool(row['is_httponly']),
            'secure': bool(row['is_secure']),
            'sameSite': 'Lax'
        })

conn.close()
Path(output).parent.mkdir(parents=True, exist_ok=True)
Path(output).write_text(json.dumps({'cookies': cookies}, indent=2))
print(f'Exported {len(cookies)} decrypted cookies to {output}')
"@

    $pyScript2 | Out-File "$env:TEMP\export_cookies2.py" -Encoding UTF8
    Write-Host "Running Python decryptor..." -ForegroundColor Yellow
    $result = python "$env:TEMP\export_cookies2.py" 2>&1
    Write-Host $result

    if (Test-Path $OutputFile) {
        $count = (Get-Content $OutputFile | ConvertFrom-Json).cookies.Count
        Write-Host "SUCCESS: $count cookies exported to $OutputFile" -ForegroundColor Green
    } else {
        Write-Host "Failed to export cookies. Installing cryptography library..." -ForegroundColor Red
        pip install cryptography 2>&1 | Out-Null
        $result = python "$env:TEMP\export_cookies2.py" 2>&1
        Write-Host $result
    }
}

# Reopen Chrome
Start-Process "chrome.exe"
Write-Host "Chrome reopened." -ForegroundColor Green
Write-Host ""
Write-Host "Done! Go back to Claude Code and say 'run'" -ForegroundColor Cyan
pause
