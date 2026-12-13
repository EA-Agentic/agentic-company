# Reviewed validation release binding for native Task admission (M5)

Source baseline: `f2002ec9b1e1a4470c7a4d6d988c6ac1131c9352`. E-VER-04 / E-REL-02 bounded implementation slice, not acceptance or production activation.

An operator can explicitly require a new text-only Task Run to match the current selected Sandbox or Staging validation release. The selection identifies exact release ID, manifest digest, channel and generation. Quote and confirmation use the existing Workspace write fence, exact reviewed release/evaluation validation, canonical immutable Agent profile hash and current active Skill dependency revisions. Actual selected conversation Skills must match that lock. The ordinary model/price/capacity/budget, Task contract and permission admission still applies. No implicit fallback, configuration mutation, credential change or additional send is introduced.

The canonical Task prompt pins the release, commit, selection event and dependency-lock digest, plus the exact Agent revision. This is bound by the existing immutable Task admission prompt/quote hashes. The native Run's existing immutable configuration pin independently records the actual Agent, selected Skill and model hashes. The admission transaction cross-checks the recorded exact Agent revision against the release before commit for both root and child. Run/Task inspection reads the stored release identity from the exact original private message, rather than claiming the channel's current head was used. Older Task prompts and ordinary Run pins retain their original format. A same-attempt continuation and explicit input resolution preserve and revalidate the original reviewed release even if the validation channel now points elsewhere; they cannot substitute a new selection. The new quote displays the same original selection. Normal fresh attempts can choose live configuration or a matching reviewed candidate explicitly.

The restricted model worker does not receive release/review tables or new grants. The admission decision owns the immutable release match. Existing worker checks retain current Task authority, configuration, selected Skill, scope and budget at claim/send/publication. A change to a later channel selection does not modify admitted work. Review validity is rechecked at each new release-bound quote/confirmation; this is not an emergency revocation mechanism for already admitted work.

## Remaining M5 boundaries

This is a live native text Run with a required reviewed configuration match, not isolated Sandbox/Staging execution, global activation, mutation of active resource versions, full runtime release enforcement or production promotion. Broader typed resource/model/tool adapters, atomic activation/rollback of resource versions and isolation require further development. Do not mark the entire E-REL-02 card complete from this slice.

## Verification to retain for the final development handoff

- Both engines: current/stale channel, wrong manifest/workspace/agent, changed current Agent/Skill, disabled or revoked review, unavailable dependency, exact request replay, concurrent selection/confirmation. No mutation or reservation on failed quote; existing confirmation guards remain.
- New release-bound Task and child/input continuation preserve exact root/channel identity and original configuration hashes; changed selection cannot silently change the same Task attempt. Ordinary/unmarked Tasks, historical pins and existing permissions remain compatible. Worker remains on its restricted role with current native fences.
- Browser: read selected candidate, quote with exact tag/hash/generation, explicit send confirmation, stale/missing release, refresh permissions, resume/answer and historical inspection. No automatic provider send or activation.
- No compile, tests, build, migration execution, provider call or deployment by the source owner. No change to canonical acceptance or paused supplemental programs.
