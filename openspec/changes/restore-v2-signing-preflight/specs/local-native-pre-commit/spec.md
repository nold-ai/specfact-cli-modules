## ADDED Requirements

### Requirement: Independent staged review in the ordinary local hook

A maintainer SHALL be able to select a locally provisioned review image by immutable image ID. The ordinary review hook SHALL run the protected Dev native review controller with the same signed reviewer and required analyzer inventory as the hosted native gate. The subject SHALL consist of the exact staged tree and its protected Dev merge base. The runner SHALL receive neither host credentials nor a binding of the host checkout.

#### Scenario: An independent controller reviews the staged tree

- **WHEN** a maintainer selects the independent local review image and makes a signed commit
- **THEN** the ordinary hook materializes a disposable review subject and requires a complete native review
- **AND** the existing secret scan, signature checks, and contract checks still apply.

#### Scenario: Independent review cannot establish completeness

- **WHEN** reviewer identity, subject identity, or a required analyzer cannot be verified
- **THEN** the hook fails and the signed commit remains blocked.
