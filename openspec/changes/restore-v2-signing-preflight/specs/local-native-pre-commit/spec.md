## ADDED Requirements

### Requirement: Independent staged review in the ordinary local hook

The hook SHALL run the protected Dev controller and signed hosted reviewer on the exact staged tree. It SHALL admit an image only when its immutable ID matches the maintainer's host Git registration. The offline runner SHALL receive neither host credentials nor a binding of the host checkout.

#### Scenario: An independent controller reviews the staged tree

- **WHEN** a maintainer selects the independent local review image and makes a signed commit
- **THEN** the ordinary hook materializes a disposable review subject and requires a complete native review
- **AND** the existing secret scan, signature checks, and contract checks still apply.

#### Scenario: Independent review cannot establish completeness

- **WHEN** reviewer identity, subject identity, or a required analyzer cannot be verified
- **THEN** the hook fails and the signed commit remains blocked.

#### Scenario: An image or retained output falls outside the host trust boundary

- **WHEN** an image is unregistered, an image override differs from the host registration, or an output path is indirection or an unsupported file
- **THEN** the hook rejects the image or output before handing it to the runner or reading it on the host.

#### Scenario: An operator chooses a non-default enforcement mode

- **WHEN** an operator explicitly selects full or shadow enforcement
- **THEN** the hook retains the existing review route and its selected policy.
