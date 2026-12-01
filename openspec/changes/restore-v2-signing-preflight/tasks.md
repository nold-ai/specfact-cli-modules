## 1. Restore the protected dispatch

- [x] 1.1 Prove that the registered workflow cannot dispatch a key check before the fix.
- [x] 1.2 Move the existing key proof into the registered workflow and gate it on the protected manual opt-in.
- [x] 1.3 Run workflow lint and positive and negative tests with disposable fixture keys.
- [ ] 1.4 Capture the exact protected-dev run and preflight job result after merge.

## 2. Run the independent review from the local hook

- [x] 2.1 Prove the existing hook cannot select independent native review.
- [x] 2.2 Provide the isolated exact staged-tree review option and retain the other hooks.
- [x] 2.3 Verify the independent review and run an ordinary signed commit.
