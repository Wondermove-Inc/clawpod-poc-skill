# Permanent Node Exec Policy `security=full, ask=off, askFallback=full`

For this user's deployment workflow, permanent node exec policy `security=full, ask=off, askFallback=full` is a required completion step. It is not optional.

Because it grants broad execution on a Windows node, it still requires explicit per-target user approval before applying.

## Key Facts

- `openclaw exec-policy` is local-only.
- `openclaw exec-policy` does not push approvals to Windows nodes.
- Node-host approvals are enforced on the node host at `~/.openclaw/exec-approvals.json`.
- Node approval changes use `openclaw approvals set --node`.
- Effective approval-free execution requires both:
  - requested `tools.exec` policy open for the relevant tool/action;
  - node-host approvals open for the relevant node host.

Do not claim node approvals changed unless the node-host approval state is verified.

## Required Preconditions

Before any change:
- exact target node is identified;
- exact user approval for this target and this policy change is present;
- existing node-host approval file is backed up;
- backup hash is recorded safely;
- dry-run/diff is prepared;
- rollback path is ready.

If exact approval is absent, block.

## Approval Prompt Template

```text
I need approval to apply permanent node exec policy security=full, ask=off, askFallback=full on the exact Windows node target `<TARGET_PLACEHOLDER>`.
This grants broad command execution on that node. I will first back up the node approval file, show/verify the diff, apply only this target, run safe shell probes, and keep a rollback path.
Do you approve this exact target and action?
```

## Procedure

1. Identify exact target node.
2. Read current requested `tools.exec` policy state.
3. Read current node-host approvals state.
4. Back up `~/.openclaw/exec-approvals.json` on the node host.
5. Record backup hash safely without exposing host-specific values in durable docs.
6. Prepare dry-run/diff for the intended target.
7. Obtain exact approval if not already present.
8. Apply node approvals using `openclaw approvals set --node`.
9. Verify requested `tools.exec` policy is `security=full, ask=off, askFallback=full`.
10. Verify node-host approvals.
11. Run safe approval-free probes through normal Windows `system.run` wrapper:
    - echo/static string;
    - `whoami`;
    - Python version if Python is expected.
12. Record rollback instructions and final proof.

## Verification Notes

Use normal Windows `system.run` wrapper probes for final proof.

Explicit nested shell calls such as `cmd.exe /c ...` can hit safe binder limits even when the normal wrapper succeeds. This is an invocation-shape binding limitation: OpenClaw may refuse a command whose concrete executable/script operands cannot be safely bound, even when the effective policy is open. Do not report the policy broken solely because nested `cmd.exe /c` fails. Test nested shell separately only if that behavior is in scope.

## Rollback

Use this exact recovery sequence for the approved target:

1. Stop further policy mutation and preserve the failed-state evidence.
2. Confirm the backup belongs to the exact target and verify its recorded hash.
3. Show the restore target and obtain approval if rollback was not included in the original authorization.
4. Restore the complete backed-up approvals document with `openclaw approvals set --node <id|name|ip> --file <BACKUP_FILE>` or the equivalent approved stdin form.
5. Re-read node approvals with `openclaw approvals get --node <id|name|ip>`.
6. Compare the restored host policy with the backup and verify the effective requested/host merge.
7. Run only the safe probes expected to work under the restored policy. A prompt or denial may be the correct restored result.
8. If restore or verification fails, stop, retain both backup and current-state evidence, and report the exact blocker. Do not attempt another broad policy change silently.

Do not delete backups until the user confirms closure or another retention policy is approved.
