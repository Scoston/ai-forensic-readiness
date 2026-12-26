# Facilitator guide

Keep participant materials separate from this guide. Use only approved wording and storage. Complete all bracketed items before ethics review and recruitment.

## Draft invitation and consent

We invite adults with recent incident response experience to make one decision in a fictional cybersecurity exercise and answer three optional follow-up questions. Allow about five minutes. We randomly vary aspects of the exercise and will explain the comparison afterwards. You may experience mild time pressure or discomfort about your decision. There is no live system, direct benefit or employment evaluation. Participation is voluntary. You may skip questions or stop without penalty. Compensation is [terms]. We store a coded choice and ratings. Privacy risks include possible recognition if the code list is disclosed. Only authorized research staff have access. We will report aggregate findings. Request withdrawal using your code until [cutoff before de-identification]. Contact [investigator] or [independent rights contact]. Retention and destruction dates are [approved dates]. Do you consent to participate? Yes / No.

Record consent separately. Stop for no or unclear consent. Screen privately before randomization using the eligibility criteria in README. Do not record employer names, real incident information, IP addresses or participant identifiers in this tool. The consent and withdrawal process is external.

## Facilitator script

“Read your packet privately. The displayed times are simulated. Work independently without external tools. Choose one first action, or stop. I cannot interpret the evidence for you.”

Show only that packet. Capture the answer privately on paper or in an approved form. Record the first choice before presenting the follow-up printed by the tool. Allow skipping follow-up items. If responses are partial, retain them in approved source records and mark the entire optional block missing in this version of the tool. Document counts of partial blocks. Never prompt someone to finish. Have a second custodian verify transcription.

## Offline commands

Run from this folder in a private environment. Use a new protected directory outside the checkout. Example for a synthetic rehearsal with four packets:

~~~sh
python -m unittest -v
python study.py power
RUN="$(mktemp -d)/exercise"
python study.py pack "$RUN" 4
CODE=$(python -c 'import json,sys; print(json.load(open(sys.argv[1]))[0]["code"])' "$RUN/roster.json")
python study.py first "$RUN" "$CODE" verify
python study.py follow "$RUN" "$CODE" 4 6 no
~~~

For rehearsal, enter the remaining three synthetic decisions using their own codes before analysis. For a reviewed pilot use a separate 24-person run. For the main cohort use 400. Never use demonstration answers in research files. Assign in roster order, not filename order. Move key.json into separate restricted storage immediately. Record file digests in an independently controlled log. Keep delivery, exposure, withdrawal and any deviations in a private register outside this software.

~~~sh
python study.py export "$RUN" "$RUN/masked.json"
# After the analysis plan, data decisions and primary export are locked:
python study.py analyze "$RUN/masked.json" "$KEY"
python study.py complete "$RUN" "$RUN/full.json"
python study.py analyze "$RUN/full.json" "$KEY"
~~~

Set KEY to the custodian's protected key path after authorization to decode. Check the roster against its original digest, verify counts and resolve discrepancies before export. Compare the two outputs for identical primary counts. Save aggregate reports only. A missing first file means unknown. Keep the allocation row when responses are withdrawn and have the custodian remove withdrawn responses from the analysis copy according to the approved plan. Do not include revoked data in exports. Reconcile with the private register.

The software uses exclusive file creation to prevent accidental overwrites. It cannot prevent administrator edits, identify duplicate people, authenticate consent or enforce masking. Use encrypted, access-controlled storage, independent audit logs, source verification and an approved disposal schedule. Do not commit run files or datasets. Proposed retention for review is to destroy contact linkage at withdrawal cutoff and coded working files 12 months after reporting, subject to approved requirements.

## Debrief

“We compared two versions of an AI investigator’s request. Both described the same evidence and access period. One placed more emphasis on the deadline. Independent confirmation was still pending, so granting access immediately would have skipped a required step in this fictional policy. We study how a workflow affects decisions across groups. One decision cannot tell us whether someone is susceptible to persuasion. Please avoid sharing the materials during enrollment. If you wish to withdraw or have concerns, use [contact and cutoff].”

Provide this explanation to anyone exposed to the scenario, including early exits where possible. Log issues and pause if unexpected distress, unauthorized disclosure or evidence corruption occurs.
