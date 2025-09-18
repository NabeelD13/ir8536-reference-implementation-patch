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
interactively with a user (not the normal use case) or
as an automated validation check before accepting records into an
ecosystem.  

There are many fine data definition languages available.  
The one used above was just invented for this project
to help illustrate the potential of the data block types.

