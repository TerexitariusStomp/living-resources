# Radio profiles

`us-dts.json` is the only active v3.2 engineering radio-parameter profile.
It is intentionally `allowed: false` because the bare ESP32-S3 host radio,
the RAK3172-T-9-SM-NI `-NI` antenna integration, the antenna selection, and
host EMC evidence are unresolved. It is suitable only for provisioning and
firmware fail-closed tests.

`historical/` contains superseded engineering profiles for audit reference.
Historical profiles must not be installed into units or treated as market
authorization.
