<#
.SYNOPSIS
    Kịch bản tự động chạy Fuzz Testing qua đêm (5 - 6 tiếng) có tính năng chống Sleep máy tính.
.DESCRIPTION
    Tự động ghi toàn bộ log vào file, giữ màn hình/CPU không bị tắt ngủ, tự động thu hoạch crash khi kết thúc.
#>

param(
    [int]$Hours = 6,
    [string]$LogFile = "fuzz_overnight_6h.log"
)

$DurationSeconds = $Hours * 3600
$WorkspaceRoot = (Resolve-Path "$PSScriptRoot\..\..").Path
Set-Location $WorkspaceRoot

Write-Host "==============================================================================" -ForegroundColor Cyan
Write-Host "  CHIẾN DỊCH FUZZ TESTING QUA ĐÊM (OVERNIGHT RUN - $Hours TIẾNG)" -ForegroundColor Yellow
Write-Host "  Thời gian bắt đầu : $(Get-Date -Format 'dd/MM/yyyy HH:mm:ss')" -ForegroundColor Green
Write-Host "  Thời lượng chạy   : $Hours tiếng ($DurationSeconds giây)" -ForegroundColor Green
Write-Host "  Tệp log đầu ra    : $WorkspaceRoot\$LogFile" -ForegroundColor Green
Write-Host "==============================================================================" -ForegroundColor Cyan

# 1. Kích hoạt tính năng chống Windows Sleep (ngăn máy tính tự tắt màn hình/ngủ khi cắm đêm)
try {
    $Signature = @'
    [DllImport("kernel32.dll", CharSet = CharSet.Auto, SetLastError = true)]
    public static extern uint SetThreadExecutionState(uint esFlags);
'@
    $Win32Sleep = Add-Type -MemberDefinition $Signature -Name "Win32SleepPrevention" -Namespace "Win32Functions" -PassThru
    # ES_CONTINUOUS (0x80000000) | ES_SYSTEM_REQUIRED (0x00000001) | ES_DISPLAY_REQUIRED (0x00000002)
    $Win32Sleep::SetThreadExecutionState(0x80000003) | Out-Null
    Write-Host "[*] Đã kích hoạt chế độ chống Windows Sleep (CPU & Màn hình duy trì hoạt động)." -ForegroundColor DarkGreen
} catch {
    Write-Warning "Không thể thiết lập chế độ chống sleep: $_"
}

# 2. Khởi động Docker Container
Write-Host "[*] Kiểm tra trạng thái Container..." -ForegroundColor DarkYellow
docker compose up -d

# 3. Thực thi Fuzz Testing và vừa ghi log vừa hiển thị tiến độ
Write-Host "[*] Fuzzer đang chạy tự động trong $Hours tiếng... Toàn bộ log đang được ghi vào $LogFile" -ForegroundColor Cyan
Write-Host "[*] Bạn có thể để máy chạy qua đêm và đi ngủ. Fuzzer sẽ tự dừng và tổng kết." -ForegroundColor Gray

$StartTime = Get-Date
docker compose exec webserver python3 /usr/src/paperless/tests/fuzzing/fuzz_parser.py /usr/src/paperless/tests/fuzzing/corpus/ -max_total_time=$DurationSeconds -print_final_stats=1 -artifact_prefix=/usr/src/paperless/tests/fuzzing/crashes/ | Tee-Object -FilePath $LogFile
$EndTime = Get-Date

# 4. Phục hồi trạng thái Sleep mặc định của Windows
try {
    # ES_CONTINUOUS (0x80000000)
    $Win32Sleep::SetThreadExecutionState(0x80000000) | Out-Null
    Write-Host "[*] Đã khôi phục chế độ quản lý năng lượng Windows về mặc định." -ForegroundColor DarkGreen
} catch {}

Write-Host "==============================================================================" -ForegroundColor Cyan
Write-Host "  [HOÀN TẤT] CHIẾN DỊCH FUZZING ĐÃ KẾT THÚC THÀNH CÔNG!" -ForegroundColor Yellow
Write-Host "  Thời gian kết thúc : $($EndTime.ToString('dd/MM/yyyy HH:mm:ss'))" -ForegroundColor Green
Write-Host "  Tổng thời gian chạy: $([math]::Round(($EndTime - $StartTime).TotalMinutes, 1)) phút" -ForegroundColor Green
Write-Host "==============================================================================" -ForegroundColor Cyan

# 5. Thu hoạch tệp crash từ Container về máy host
Write-Host "[*] Đang đồng bộ thư mục crashes từ Container về máy host..." -ForegroundColor DarkYellow
docker cp paperless-webserver:/usr/src/paperless/tests/fuzzing/crashes/. tests\fuzzing\crashes\ 2>$null

Write-Host "[*] Log đầy đủ đã được lưu tại: $WorkspaceRoot\$LogFile" -ForegroundColor Green
