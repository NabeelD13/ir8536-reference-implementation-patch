# README for `datablocktypes/`

## Example Data Block Type Definitions

It is expected that ecosystems will have required fields 
for certain record types.  The `datablocktypes/` folder
shows examples of how one might specify fields.

In the [`chip.yml`](chip.yml) file, we see a notional example
of three fields that are required in the record's data block
field if the data block type is `chip`:

```yaml
chip:
  eventTypes: [ make, ]
  properties:
    arch:
      description: "The chip architecture, eg, x64 or arm"
      type: string
    speed:
      description: "The speed of the chip, in some units"
      type: number
    units:
      description: "The units used to describe the speed, eg, Ghz"
      type: string
```

These definitions could be used if creating a record 
interactively with a user(not the normal use case) or
as a validation check before accepting records into an
ecosystem.  There are many fine data definition languages
available.

# NOTICE

This software (or technical data) was produced for the U. S.
Government under contract SB-1341-14-CQ-0010, and is subject to the
Rights in Data-General Clause 52.227-14, Alt. IV (DEC 2007)

© 2025 The MITRE Corporation.