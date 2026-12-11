# Board definitions

`beryllium/board.dts` and `beryllium/soc.dtsi` are exported from the active kernel board package, not the older standalone initialization package.

Hardware register addresses and shared partition type identifiers remain. The owner-specific storage `unique-guid` is zeroed. The described storage ranges reflect one experimental layout and **are not a generic partitioning recipe**. The one-core boot arguments in this board file are conservative board defaults, not the full tested eight-core experiment configuration.

No active `config.plist`, Apple identity, credentials, firmware, or device-runner configuration is included. Privately verify the panel, UEFI mapping, GPT identity, ranges, write windows, and safety gates before building an owner-specific boot image. An all-zero partition GUID is deliberately unconfigured, not permission to match an arbitrary partition.
