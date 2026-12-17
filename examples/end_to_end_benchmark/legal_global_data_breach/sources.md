# Real-world sources: legal_global_data_breach

Read by the real-world reviewer for this benchmark only: to fact-check the fixed workflow, and later each change (where they are extra to the record's own source).

## NIST incident handling guides

For anything about detecting, containing, evidencing or eradicating a security incident (sentences checked 2026-12-17):

- [SP 800-61r3](https://nvlpubs.nist.gov/nistpubs/specialpublications/nist.sp.800-61r3.pdf) (April 2025, current). No statement on containment timing was found in it.
- [SP 800-61r2](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-61r2.pdf) (August 2012, withdrawn and superseded by r3; say so when you rely on it).
  - 3.2.4: "The initial analysis should provide enough information for the team to prioritize subsequent activities, such as containment of the incident and deeper analysis of the effects of the incident."
  - Table 3-5 checklist: item 4 "Acquire, preserve, secure, and document evidence", then item 5 "Contain the incident".
  - 3.3.1: "Containment is important before an incident overwhelms resources or increases damage."

The sections below were added 2026-12-17. Each quoted sentence was matched against the downloaded document.

## EU GDPR, Regulation (EU) 2016/679

[Official text](https://eur-lex.europa.eu/eli/reg/2016/679/oj). Personal data of people in the EU.

- Art. 33(1), regulator: "the controller shall without undue delay and, where feasible, not later than 72 hours after having become aware of it, notify the personal data breach to the supervisory authority"
- Art. 33(2), vendors as processors: "The processor shall notify the controller without undue delay after becoming aware of a personal data breach."
- Art. 33(4), phases: "the information may be provided in phases without undue further delay."
- Art. 33(5), records: "The controller shall document any personal data breaches, comprising the facts relating to the personal data breach, its effects and the remedial action taken."
- Art. 34(1), individuals: "When the personal data breach is likely to result in a high risk to the rights and freedoms of natural persons, the controller shall communicate the personal data breach to the data subject without undue delay."
- Art. 28(3)(f), vendor duty: "assists the controller in ensuring compliance with the obligations pursuant to Articles 32 to 36"

## EDPB Guidelines 9/2022 on breach notification (v2.0)

[Guidelines](https://www.edpb.europa.eu/system/files/2023-04/edpb_guidelines_202209_personal_data_breach_notification_v2.0_en.pdf). When the 72 hours start.

- "a controller should be regarded as having become “aware” when that controller has a reasonable degree of certainty that a security incident has occurred that has led to personal data being compromised."
- "it is expected that the initial investigation should begin as soon as possible and establish with a reasonable degree of certainty whether a breach has taken place; a more detailed investigation can then follow."
- Para 39, notifying and containing run together: "At the same time, the controller should act to contain and recover the breach."
- Para 39, documenting: "Documentation of the breach should take place as it develops."
- Para 45, vendors report early: "the EDPB recommends the processor promptly notifies the controller, with further information about the breach provided in phases as more details become available."

## US HIPAA Breach Notification Rule, 45 CFR 164 Subpart D

[eCFR](https://www.ecfr.gov/current/title-45/subtitle-A/subchapter-C/part-164/subpart-D). Only if protected health information is involved.

- 164.404(b), individuals: "without unreasonable delay and in no case later than 60 calendar days after discovery of a breach."
- 164.410, vendors: "A business associate shall, following the discovery of a breach of unsecured protected health information, notify the covered entity of such breach."

## US FTC, Data Breach Response: A Guide for Business

[Guide](https://www.ftc.gov/business-guidance/resources/data-breach-response-guide-business). General practice.

- "Do not destroy evidence."
- "Talk to your legal counsel."
- "ensure your service providers are taking the necessary steps to make sure another breach does not occur."

## US Federal Rules of Civil Procedure, Rule 37(e) (1 December 2024 edition)

[Rules](https://www.uscourts.gov/sites/default/files/2025-02/federal-rules-of-civil-procedure-dec-1-2024_0.pdf). Why a legal hold matters.

- "If electronically stored information that should have been preserved in the anticipation or conduct of litigation is lost because a party failed to take reasonable steps to preserve it"

## NIST SP 800-86, forensics in incident response

[SP 800-86](https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-86.pdf). Chain of custody.

- "a clearly defined chain of custody should be followed to avoid allegations of mishandling or tampering of evidence."

## Privilege: work product, US Federal Rules of Civil Procedure, Rule 26(b)(3)

[Rules](https://www.uscourts.gov/sites/default/files/2025-02/federal-rules-of-civil-procedure-dec-1-2024_0.pdf). Protection for material prepared for litigation.

- "Ordinarily, a party may not discover documents and tangible things that are prepared in anticipation of litigation or for trial by or for another party or its representative"

## US state law: California

[Attorney General page](https://oag.ca.gov/privacy/databreach/reporting). One state only; the workflow names no states.

- "California law requires a business or state agency to notify any California resident whose unencrypted personal information, as defined, was acquired, or reasonably believed to have been acquired, by an unauthorized person."
- "Any person or business that is required to issue a security breach notification to more than 500 California residents as a result of a single breach of the security system shall electronically submit a single sample copy of that security breach notification"

## SEC cybersecurity disclosure rule (88 FR 51896, 4 August 2023)

[Federal Register](https://www.govinfo.gov/content/pkg/FR-2023-08-04/pdf/2023-16194.pdf). Only for companies that report to the SEC; the workflow does not say it is one.

- "An Item 1.05 Form 8–K must be filed within four business days of determining an incident was material."

## Not covered

Attorney-client privilege itself (only work product is above), deadlines under US state laws, and states other than California. Report these as not checked.
