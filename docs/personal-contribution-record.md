# Personal contribution and learning record

Team: **Lior Mashaich and Sharon Elimelech**. Supervisor: **Zimon Roi**. Institution: **HIT**. Course: **AB- Ai Security**.

The record was compiled on **November 28, 2026** from the project conversation and existing repository artifacts. That is the documentation date, not an invented date for earlier activity. The agreed November 2026-July 2027 calendar remains the schedule for student walkthroughs, reviews and presentation preparation.

### Contributions supported by the available record

| Student | Recorded contribution or learning | Evidence and scope |
| --- | --- | --- |
| Lior Mashaich | Directed the staged project work; requested an external generalization audit after questioning the high internal accuracy; required preservation of existing models and separation of training from tests. | Explicit requests in the project conversation; the resulting audit, refresh and model comparisons are documented in the stage reports. This records project direction and scientific questions, not personal authorship of every implementation. |
| Lior Mashaich | Requested same-cohort evaluation of the ready-made classifier and required the final protocol to be fixed before scoring the 703 reserve messages. | Explicit conversation requests, the current comparison and the frozen final-evaluation report. |
| Lior Mashaich | Specified English documentation, complete team names, submission-template alignment, the November-July allocation, and completion of the personal record. | Conversation instructions and the corresponding documentation revisions. |
| Lior Mashaich | Participated in the two-week security/AI foundation study. | Reported by Lior Mashaich for the team. The topic list is supplied; exact study dates and individual notes were not supplied. |
| Sharon Elimelech | Participated in the same two-week security/AI foundation study. | Reported by Lior Mashaich for both students. No separate statement, dated exercise or completed peer review from Sharon Elimelech is in the available record. |

### Prepared individual work and learning accounts

The accounts below fully describe both students' allocated areas, the completed project outputs, relevant code/reports, learning points and existing checks. They are **prepared role-based accounts**, not signed personal claims of having written or reviewed that code. The learning notes summarize the project material for study; they are not quotations of a student's own reflection. AI assistance was used for implementation, experiments and document preparation. Individual walkthroughs and peer sign-off are not asserted without a report of those activities.

Each package retains five responsibility units per student. Fifty units each means equal allocated responsibility, not fifty completed hours or proof of equal actual effort.

### W01 - Security and AI foundations

**Recorded project output.** The team reported a two-week study period covering cryptography, keys, hashing, HMAC, salt, TLS, certificates, revocation, models, generative AI, Hugging Face and agents. The book contains the shared glossary and ten-session review allocation.

**Lior Mashaich - individual account.** Consolidate cryptography, public/private keys, HMAC/salt, certificates and model-card concepts; lead the five corresponding review sessions assigned in the work plan.

**Sharon Elimelech - individual account.** Consolidate symmetric-key handling, cipher/hash distinctions, TLS, revocation and agent concepts; lead the other five assigned review sessions.

**Prepared learning note.** Encryption protects confidentiality; hashing and authentication serve different purposes. A protected connection does not establish that an email is legitimate. The implemented classifier is not an autonomous agent.

**Existing verification.** The book contains the reported topic list and the ten-session allocation. The two-week study is user-reported; no dated personal exercise or peer review was supplied.

**Evidence:** [project-book](project-book.md), [learning-and-contributions](learning-and-contributions.md).

### W02 - Requirements, contracts and validation

**Recorded project output.** The English specification, STRIDE analysis, component/sequence UML, typed email/result contracts, command-line validation and synthetic test fixtures are present.

**Lior Mashaich - individual account.** Take responsibility for requirements, component boundaries, email/result contracts and the command-line setup path; explain how input becomes a valid inference request.

**Sharon Elimelech - individual account.** Take responsibility for STRIDE, sequence flow, invalid-input cases and validation fixtures; explain how malformed input is rejected and how errors reach the caller.

**Prepared learning note.** A contract makes field and state assumptions explicit. Unit tests check valid and invalid cases; threat analysis connects misuse scenarios to concrete controls.

**Existing verification.** Contract/CLI checks and their historical outcomes are recorded in the stage log. The linked tests are implementation evidence, not an assertion that a named student ran them.

**Evidence:** [contracts](contracts.md), [validation](../src/phishguard/validation.py), [test_contracts](../tests/test_contracts.py), [test_cli](../tests/test_cli.py).

### W03 - Data provenance and grouped splits

**Recorded project output.** Reviewed source manifests, data ingestion, text extraction, label normalization, deduplication and grouped train/validation/test preparation are implemented and documented.

**Lior Mashaich - individual account.** Take responsibility for source/license provenance, acquisition, MIME/text extraction and ingestion failures; trace a source record into the normalized dataset.

**Sharon Elimelech - individual account.** Take responsibility for label quality, related-example grouping, split validation and leakage checks; explain why a related email and its variants stay together.

**Prepared learning note.** Randomly separating related messages can inflate measured performance. Source provenance and publisher labels constrain what a result can support.

**Existing verification.** The dataset guide and stage log record the prepared splits and verification. Later relatedness limitations remain disclosed in the generalization audit.

**Evidence:** [dataset](dataset.md), [verification](../src/phishguard/datasets/verification.py), [test_datasets](../tests/test_datasets.py).

### W04 - Classical baseline and evaluation

**Recorded project output.** A TF-IDF/logistic-regression baseline, saved model artifacts, local inference and measured evaluation were produced. The original baseline is preserved alongside the later separate baseline v2.

**Lior Mashaich - individual account.** Take responsibility for the baseline training pipeline, fitting the vectorizer on training data, artifact persistence and inference; explain the path from text features to a score.

**Sharon Elimelech - individual account.** Take responsibility for confusion counts, precision/recall/F1, threshold selection on validation data and leakage tests; explain the costs of false alarms and missed phishing.

**Prepared learning note.** High accuracy on one corpus does not prove generalization or, by itself, overfitting. Threshold choice changes the false-positive/false-negative trade-off and must not be selected from final test results.

**Existing verification.** The baseline report records training/evaluation and reproduction. The subsequent external audit was requested after the high internal score was questioned.

**Evidence:** [baseline](baseline.md), [model](../src/phishguard/baseline/model.py), [metrics](../src/phishguard/baseline/metrics.py), [test_baseline](../tests/test_baseline.py).

### W05 - Pretrained comparison and generalization audit

**Recorded project output.** A pinned Hugging Face classifier was evaluated. The external audit exposed a transfer-performance gap; real-mail development data and targeted parsing repairs supported a separate baseline-v2 study. The current same-cohort comparison is documented.

**Lior Mashaich - individual account.** Take responsibility for model/source review, the pinned inference adapter, ingestion/MIME repairs and separate refreshed artifacts; explain the difference between a ready-made task classifier and a model trained locally.

**Sharon Elimelech - individual account.** Take responsibility for label mapping, comparable evaluation cohorts, relatedness checks, uncertainty and the disclosed review-boundary deviation; explain the limits of the external challenge labels and sources.

**Prepared learning note.** Domain shift, synthetic templates, label uncertainty and source bias can change rankings. A larger pretrained model does not automatically win every comparison, and unknown upstream overlap limits independence claims.

**Existing verification.** The linked reports record frozen-cohort comparisons, preservation checks and their limitations. No additional external evaluation was run for this contribution record.

**Evidence:** [pretrained](pretrained.md), [generalization-audit](generalization-audit.md), [baseline-refresh](baseline-refresh.md), [current-comparison](current-comparison.md), [adapter](../src/phishguard/pretrained/adapter.py).

### W06 - Task-specific BERT-Tiny fine-tuning

**Recorded project output.** A small pretrained BERT encoder was fine-tuned locally for phishing classification, using training data and validation-only checkpoint/threshold selection. Its artifact and reproduced measurements are preserved.

**Lior Mashaich - individual account.** Take responsibility for the training runner, configuration, seeds, optimizer and checkpoint artifacts; explain which encoder and classification-head weights are updated.

**Sharon Elimelech - individual account.** Take responsibility for tokenization and truncation, split boundaries, validation-only selection, paired evaluation and reproduction; explain why a long email may be only partly visible to a model.

**Prepared learning note.** Fine-tuning adapts a pretrained encoder to the task; it is different from downloading an already trained phishing detector. Model size, token limits and selection protocol affect both results and interpretation.

**Existing verification.** The fine-tuning report records measured results, validation selection, same-seed reproduction and bounded error review.

**Evidence:** [finetuned](finetuned.md), [training](../src/phishguard/finetune/training.py), [evaluation](../src/phishguard/finetune/evaluation.py), [test_finetune](../tests/test_finetune.py).

### W07 - Controlled text perturbation experiment

**Recorded project output.** A bounded transformation bank, parent/group lineage, query limits and paired robustness evaluation were implemented. The original models and thresholds were retained throughout the experiment.

**Lior Mashaich - individual account.** Take responsibility for deterministic transformations, lineage preservation and the query-budget runner; trace an invented example from original text to bounded variants.

**Sharon Elimelech - individual account.** Take responsibility for meaning/label-preservation review, paired metrics, conditional attack-success denominators and test fixtures; explain what the bounded review can and cannot validate.

**Prepared learning note.** A successful prediction change is not automatically a valid evasion. Attack-success rate depends on its eligible denominator, and a limited transformation bank does not represent every possible attack.

**Existing verification.** The controlled-evasion report records the bank freeze, unchanged-model comparison, bounded validity review and reproduced measurements.

**Evidence:** [controlled-evasion](controlled-evasion.md), [perturbations](../src/phishguard/evasion/perturbations.py), [metrics](../src/phishguard/evasion/metrics.py), [test_evasion](../tests/test_evasion.py).

### W08 - Separate augmentation defense

**Recorded project output.** A separate BERT defense was trained with training-only augmentation and compared with the preserved original models on clean and perturbed inputs. Fixed/fresh comparison and clean-performance costs are documented.

**Lior Mashaich - individual account.** Take responsibility for loading the defended artifact, keeping original artifacts separate and comparing clean inference; explain why the original model remains a necessary control.

**Sharon Elimelech - individual account.** Take responsibility for training-only augmentation, defense training, validation selection and verification; trace generated training variants back to their allowed parent examples.

**Prepared learning note.** Augmentation may improve robustness to some changes while affecting clean performance. Evaluation examples must not be reused as augmentation training data, and robustness gains need separate controls.

**Existing verification.** The defense report records preservation, independent verification and fixed/fresh robustness comparisons with disclosed limits.

**Evidence:** [robustness-defense](robustness-defense.md), [test_defense](../tests/test_defense.py), [test_defense_verification](../tests/test_defense_verification.py).

### W09 - Local frontend and inference integration

**Recorded project output.** The local Gradio frontend accepts subject/body text, supports four fixed models and displays the score, threshold, decision, model identity and limited explanatory evidence. Validation, privacy/error controls and desktop/mobile checks are documented.

**Lior Mashaich - individual account.** Take responsibility for the UI, model registry, input-length handling, local startup and demonstration flow; explain how the selected model produces the displayed result.

**Sharon Elimelech - individual account.** Take responsibility for signed baseline feature contributions versus noncausal text indicators, private error handling and usability checks; explain why a displayed score is not a guarantee of safety.

**Prepared learning note.** A usable interface must explain uncertainty and limits. Inference is not training; clearing the visible form is not a promise of secure memory erasure. The local demo has no mailbox connector or user database.

**Existing verification.** Existing browser-check evidence covers all four models, input/error behavior and desktop/mobile layouts. This record does not claim a new browser test or a currently running server.

**Evidence:** [demo](demo.md), [ui](../src/phishguard/demo/ui.py), [service](../src/phishguard/demo/service.py), [test_demo](../tests/test_demo.py), [demo-browser-checks](reports/demo-browser-checks.json).

### W10 - Frozen final evaluation and submission materials

**Recorded project output.** The final protocol was committed before scoring the 703-message reserve. Two full runs and independent verification are recorded. The English book, One Pager, slides, graphs, poster and local submission package have been prepared; no recorded video or completed course submission is claimed.

**Lior Mashaich - individual account.** Take responsibility for protocol/reproduction explanations, architecture, source packaging and the demonstration recording segment; trace the frozen settings to the final results.

**Sharon Elimelech - individual account.** Take responsibility for comparative conclusions, uncertainty, graphs, One Pager, slide narrative and the results recording segment; explain why the evaluated datasets do not justify a universal winner.

**Prepared learning note.** A preregistered protocol separates evaluation from tuning. The final reserve is now consumed evidence, and future improvements need a new held-out cohort. A finished artifact is separate from presentation rehearsal and actual course submission.

**Existing verification.** The final report and verifier document repeatability and unchanged artifacts. Historical software checks remain historical; no training, scoring or reserve reuse was performed for this update.

**Evidence:** [final-evaluation](final-evaluation.md), [final-verification](reports/final-verification.json), [verify_final](../scripts/verify_final.py), [submission](submission.md), [presentation](presentation.md), [one-pager](one-pager.md).

## Record status

The supporting project outputs are present, and the role-based accounts and learning notes are filled for all ten packages. The available personal evidence is recorded above. Actual hours, exact earlier activity dates, individual code authorship and completed peer reviews remain unreported. December 2026-July 2027 walkthroughs are future plans as of the record date. No signature, attendance entry, video or course-submission confirmation has been generated.

The [monthly register](learning-and-contributions.md) preserves the agreed calendar. The [editable CSV](contribution-log.csv) now includes a completed-output summary, an individual account, a learning note and verification references for every student/month; its actual-activity fields record only the available personal evidence.
