# Deploy Proof

Date: 2026-05-20

Target repository: https://github.com/wang2-lat/deepseek-tui

Local verification:

```text
python3 -m unittest discover -s tests -p 'test_*.py'
Ran 3 tests: OK

python3 -m compileall deepseek_tui tests
OK

python3 -m deepseek_tui --help
Printed CLI help successfully
```

