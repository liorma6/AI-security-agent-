# PhishGuard specification

The [PhishGuard project book](project-book.md) is the canonical system specification and course submission source. It contains the eight required chapters: background, objectives, technical requirements, STRIDE, unit tests, conclusions, UML architecture and work plan.

Current status: stages 0-9 and additional checkpoints 4a/4b completed. Python contracts, reviewed data preparation, frozen grouped splits, baseline training/evaluation, safe model persistence, pretrained comparison, external generalization audit, real-mail data refresh, separately trained baseline v2, reproduced BERT-Tiny fine-tuning, bounded controlled evasion, a separately trained augmentation defense and local inference are available. See the [contract reference](contracts.md), [dataset guide](dataset.md), [baseline report](baseline.md), [pretrained comparison](pretrained.md), [generalization audit](generalization-audit.md), [baseline refresh with limitations](baseline-refresh.md), [fine-tuned comparison](finetuned.md), [controlled evasion](controlled-evasion.md) and [augmentation defense](robustness-defense.md). The [local demo](demo.md) and [current same-cohort comparison](current-comparison.md) are implemented and checked. The [frozen final evaluation](final-evaluation.md) is complete with two identical full runs, unchanged models and text-free review. The [submission package](submission.md) and [presentation](presentation.md) are prepared; personal student review and actual submission remain open. All twelve implementation milestones are complete. The [stage log](stage-log.md) records completed checks and their scope.

Use the [implementation plan](implementation-plan.md) for stage order and acceptance criteria. Use the root [README](../README.md) for the capabilities and commands available in the current checkout. Update the project book as implementation proceeds; do not maintain a second competing specification here.

Revision 2.0 adds confirmed team/supervisor/course details, formal use cases, current-state requirements traceability, measured graphs, actual screenshots and a labeled interface wireframe. See the [submission coverage review](submission-review.md) and [One Pager](one-pager.md).

Revision 2.1 adds the confirmed November 2026-July 2027 [student learning and contribution register](learning-and-contributions.md), equal monthly allocation and an [editable evidence log](contribution-log.csv). Planned student activity remains distinct from completed implementation and reported past study.

Revision 2.2 records alignment with the supplied Word and PowerPoint course templates, including required sections, institutional design, Calibri, progress comparison and pending private student-ID fields. See [template compliance](template-compliance.md).

Revision 2.3 records completion of the privately supplied student-ID fields in local submission exports. The identifiers remain outside the public repository; the template content and research results are unchanged.

Revision 2.4 incorporates the [filled personal contribution and learning accounts](personal-contribution-record.md) in book section 8.7 and populates the monthly evidence log. Reported personal activity, completed project artifacts and future student reviews are distinguished.

Revision 2.5 added the [single-service Vercel target](deployment.md), implemented FastAPI/HTML interface, cloud threat boundary and local compatibility evidence. The original research implementation and model artifacts remain preserved.

Revision 2.6 records successful Vercel Hobby publication, the verified [public demo](https://phishguard-delta-hazel.vercel.app), 375 passing tests, build compatibility fixes and twelve public-cloud inference comparisons. The final reserve, model weights and thresholds were not changed. See the [cloud verification record](reports/hosting-cloud-checks.json).
