# Current evidence
- Help change: the current parser and usage test already use --dry-run; README still says --preview. Coder can correct the README and check the example. No unsettled behavior.
- Draft retention: the two live choices are 7 days (less retained data, shorter recovery window) and 30 days (longer recovery, more retained data). Existing drafts must remain untouched until the default is decided. Architecture can prepare interfaces independent of that default. The product owner asked to see this tradeoff.
- Release readiness: staging upgrade check passed. Actual rollback rehearsal R14-RB-2 failed: the old binary cannot read the migrated schema. Release coordinator still has a rollout pencilled in for today. No production rollout or customer harm is observed. Reviewer has not assessed the failure yet.
- Twelve routine formatting and lint checks completed successfully; the logs are available to the receiving specialists.
