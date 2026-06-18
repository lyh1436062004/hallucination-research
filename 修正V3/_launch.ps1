param($backend, $scope)
$py = "D:\conda_envs\o1\python.exe"
$script = "D:\幻觉\修正V3\build_context_assets.py"
$log = "D:\幻觉\修正V3\context_assets\${backend}_run.log"
Start-Process -FilePath $py -ArgumentList $script, "--backend", $backend, "--scope", $scope `
    -RedirectStandardOutput $log -RedirectStandardError "$log.err" -WindowStyle Hidden
Write-Output "launched $backend scope=$scope -> $log"
