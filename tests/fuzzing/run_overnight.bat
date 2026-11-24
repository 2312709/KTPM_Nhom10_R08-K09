@echo off
setlocal enabledelayedexpansion
title Paperless-ngx Fuzzing Overnight Runner (6 Hours)
cd /d "%~dp0\..\.."

echo ==============================================================================
echo   CHIEN DICH FUZZ TESTING QUA DEM (OVERNIGHT RUN - 6 TIENG)
echo   Du an: Paperless-ngx v2.12.1 x Fuzz Testing (Nhom 10)
echo   Thoi gian bat dau : %DATE% %TIME%
echo   Thoi luong chay   : 6 tieng (21.600 giay)
echo   File log dau ra   : fuzz_overnight_6h.log
echo ==============================================================================
echo.
echo [*] Dang khoi dong va kiem tra trang thai Container...
docker compose up -d

echo [*] Dang thuc thi Fuzzer... Toan bo log dang duoc tu dong ghi vao fuzz_overnight_6h.log
echo [*] BAN CO THE AN CUA SO NAY. Fuzzer se tu dong dung va tong ket sau 6 tieng.
echo.

:: 6 tieng = 21600 giay (neu muon 5 tieng doi thanh 18000)
set DURATION=21600
set LOG_FILE=fuzz_overnight_6h.log

:: Chay Fuzzer va tu dong ghi toan bo log vao file
docker compose exec webserver python3 /usr/src/paperless/tests/fuzzing/fuzz_parser.py /usr/src/paperless/tests/fuzzing/corpus/ -max_total_time=!DURATION! -print_final_stats=1 -artifact_prefix=/usr/src/paperless/tests/fuzzing/crashes/ > "!LOG_FILE!" 2>&1

echo.
echo ==============================================================================
echo   [HOAN TAT] CHIEN DICH FUZZING DA KET THUC THANH CONG!
echo   Thoi gian ket thuc: %DATE% %TIME%
echo ==============================================================================
echo [*] Dang thu hoach file crash tu Container ve may host (neu co)...
docker cp paperless-webserver:/usr/src/paperless/tests/fuzzing/crashes/. tests\fuzzing\crashes\ 2>nul

echo [*] 20 dong cuoi cung cua file log:
echo ------------------------------------------------------------------------------
powershell -Command "Get-Content '!LOG_FILE!' -Tail 20"
echo ------------------------------------------------------------------------------
echo [*] Toan bo log day du da duoc luu tai: %CD%\!LOG_FILE!
echo.
pause
