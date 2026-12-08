# Exact ADR445 data prereview

Reviewer: /root/final_data_review, fresh nonimplementer.
Decision: APPROVE for parent adoption and bounded implementation only.
Reviewed Proposed ADR445 SHA256: 0bca645f60b305976986ed82c42a9a7f5a0f758d4f396fe2a8f2fcb28b7f1aaf.
Base implementation: second_cohort_evaluator.py at365820fc7.

The current evaluator's final expired() call precedes terminal() full economic JSON assembly, serialization, write and fsync. An injected delay can cross the sole window with no subsequent decision sample; the proposed collected RED test is a legitimate concrete timing witness. No market sources or registered roots need to be touched.

The finite durable UNCOMMITTED candidate then aware in-window decision then small metadata-only commit correctly separates scientific completion from final bookkeeping. All economics/serialization/candidate durability must precede the decision. Late economic candidate durability gives INCOMPLETE, with no authoritative accounts/screen. An in-window durable candidate followed only by late status metadata does not extend computation. No recursive clock assertion or hard I/O deadline is claimed.

The amended storage contract is honest: structural readers validate bytes/identity/time/hash, not successful pastfsync or absence of knownwritererrors. Observed commit write/fsync failure propagates, best-effort invalidates receipt, never returns COMPLETE; cleanup failure retains forensic bytes with explicit known-INCOMPLETE qualification. Ordinary storageerror+cleanup tests must make readers refuse; cleanupfailure test must not claim readerproof ofdurability. Physicalfilesystemsemantics/successfulstorage assumptions remain explicit. No infallible persistence marker is invented.

The scope preserves all current444 defaults, two-second pacing, source manifest/protocol/cohort and source-all-or-nothing policy. Original418/424/425 stays byte-exact; existing roots/cohorts, all prior trials and strict10bp fundedFraction criteria stay frozen. No new trial or alpha claim.

Complete fourcase offline469-source64-label retained artifacts are appropriate integration evidence, including nativeNYmidnight05/04UTC while modeled16NY/earlyclose timestamps remain separate geometry. They do not prove actualvendor close/fill/totalreturn truth. FinalSPYsourcefailure must retain468names and no candidate/account. Flat andpositive-tie screens must fail by original exact endpoints.

Approval is preimplementation methodology/data review, not final code/artifactapproval. Parent must accept before code, observe realcollectedRED, retain failing conformance ifany, and obtain fresh nonimplementing finalreviews/fullgate/exactCI beforepublication. No paid/API/key/cloud/broker action or root/provider execution authorized now.
