# Deploy Proof

Date: 2026-05-20

Target repository: https://github.com/wang2-lat/deepseek-tui

Web reverse proxy:

```text
Upstream: https://github.com/Fly143/deepseek-free-api
Local clone: /Users/wangzhaoye/deepseek-web-proxy
LaunchAgent: /Users/wangzhaoye/Library/LaunchAgents/com.wangzhaoye.deepseek-web-proxy.plist
Admin: http://localhost:8000/admin
API: http://localhost:8000/v1
Health: {"status":"waiting","configured":false,"accounts":0,"valid":0}
```

Local verification:

```text
python3 -m unittest discover -s tests -p 'test_*.py'
Ran 4 tests: OK

python3 -m compileall deepseek_tui tests
OK

python3 -m deepseek_tui --help
Printed CLI help successfully
```
