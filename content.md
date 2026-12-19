---
subtitle: A proposal to safeguard Bitcoin from an ECC break with minimal risk.
updated: Dec 19 2026
---

An important step for Bitcoin is generalizing its security beyond the lifetime of a
single crypto system. While we are not aware of any substantiated evidence for an ECC
break, caution and planning are still reasonable.

**Hashstone** is a proposal that prepares Bitcoin for the possibility of an ECC weakness
in the least invasive way.  It is a subset of [the Waystone
proposal](https://delvingbitcoin.org/t/waystone-bitcoin-cryptography-upgrade-proposal/3789) by
other Bitcoin developers.

Our view is that Bitcoin would be better served by a smaller, simpler proposal that
gives users more flexibility to manage a potential migration to new crypto systems.

A chief goal is to retain the existing security guarantees and
functionality of Bitcoin in a new context where hash-based signature schemes can be
used in an opt-in manner for **additive security**.

**Note:** Hashstone is [hashcover.org](https://hashcover.org) with the addition of the
521r curve opcode. The addition comes after significant community demand for additional
ECC options.

## Philosophy

1. The right approach is the most minimal change that solves for a possible ECC failure.
2. secp256k1 could still be very useful even under weakened security.
3. P2MR is a useful concept in its own right.
4. Other cryptographic schemes can be considered over time, and shouldn't be included
   into this "fix" without very clear rationale.
5. Making use of a hash-based signature scheme should not require users to adopt new
   assumptions or rules unrelated to the use of that new scheme.

## Details

Hashstone is a simple proposal that implements three changes in Bitcoin:

1. Pay-to-merkle-root (`P2MR`): a way to
   efficiently hide script trees under a hash
   ([BIP-360](https://github.com/bitcoin/bips/blob/master/bip-0360.mediawiki)).
2. [SHRINCS](https://github.com/SHRINCS/shrincs-bip/blob/main/SHRINCS.md)
   signature verification: a compact hash-based signature
   scheme that is quantum-resistant.
3. 521r curve verification will be added to
   `CHECKSIG` et al. in segwit v2 scripts using a Schnorr-based secp521r1
   signature scheme (66-byte public keys and 131-byte signatures), as in
   Waystone. We plan to use e.g.
   [`libsecp521r1`](https://github.com/rbitcoin-org/libsecp521r1).

There will be no other major changes included in the proposal.

## Roadmap

- Develop initial implementation and any accompanying BIPs
    - BIPs: [`bitcoin-hashcover/bips`](https://github.com/bitcoin/bips/compare/master...bitcoin-hashcover:bips:p2mr-checkshrincs)
    - Implementation: [`bitcoin-hashcover/bitcoin`](https://github.com/bitcoin-hashcover/bitcoin/tree/p2mr-checkshrincs),
      [`rbitcoin`](https://github.com/rbitcoin-org/rbitcoin)
- Test comprehensively
- Wait for more information / community consensus

## What's wrong with the other proposal? {#whats-wrong}

The authors believe that [the other proposal](https://delvingbitcoin.org/t/waystone-bitcoin-cryptography-upgrade-proposal/3789) suffers from a few
shortcomings.

### Why not just stay on existing output types?

One response from advocates from the original proposal is "if you don't like the new
proposal, why not just continue to use existing output types?"

There are real penalties in "staying behind," especially if a given user is concerned
about the potential for weakened ECC, but doesn't agree with the original proposal's
philosophy.

Staying on segwit v0 means staying on ECDSA, and losing all Taproot's benefits for
Arks, security vaults, inheritance, and so on. ECDSA also has much weaker security
proofs than Schnorr.

Staying on taproot while others move to the new output type splits the anonymity set in
two, worsening privacy for everybody. It almost means being more exposed to
steady-state ECC weaknesses, since the top-level key is not covered by a hash.

Bitcoin development discussion also has also historically favored only adding new
script capabilities to the latest output types. It is possible that segwit v0 and v1
will be considered "legacy" after a proposal like this merges, which would force users
onto highly constrained usage semantics if they want to benefit from future
improvements.

### A simpler path

We believe that simply giving users a new SHRINCS verification opcode in
the familiar Bitcoin script context has a number of benefits: it simplifies this change,
wallet implementors retain optionality, and any number of existing scripting capabilities
can make use of P2MR.

## Differences from Waystone {#waystone}

### Standalone secp256k1

Hashstone allows standalone secp256k1 keys in P2MR, so users can use the new output
type with existing assumptions before opting into stronger cryptography. Waystone
requires every P2MR key to include secp521r1, SHRINCS, or a hybrid of those.
TBD: confirm and expand the rationale for this choice.

### Key types and opcodes

Waystone selects the key type with a prefix byte on keys passed to the existing
`CHECKSIG` family of opcodes. Hashstone adds a separate SHRINCS verification opcode
and extends `CHECKSIG` et al. for 521r in segwit v2 scripts. TBD: state how key and
signature encodings will align with Waystone.

### Explicit hybrids

Waystone defines combined key and signature types for P-521 + SHRINCS and for
variants that add secp256k1. Hashstone treats the schemes as separate primitives
that can be composed with script. TBD: describe how non-malleability and additive
security are handled without consensus-defined hybrids.

### 521r signature scheme and encoding

Like Waystone, Hashstone uses a Schnorr-based secp521r1 scheme with 66-byte public
keys and 131-byte signatures, and excludes ECDSA. `libsecp521r1` is the likely
implementation. TBD: confirm any remaining encoding details.

### SHRINCS sizing and resource limits

Waystone cites BIP-0363, gives stateless and stateful SHRINCS signature sizes, and
changes stack-size limits for certain opcodes. Hashstone will need corresponding
changes for SHRINCS verification; TBD: detail stack/witness limits and whether
stateful signatures are supported.

### Leaf type and script semantics

Hashstone uses BIP-360 P2MR. TBD: define the leaf type and confirm that its script
semantics otherwise match BIP-342, apart from the SHRINCS and 521r additions.

### Rationale

Waystone gives rationale for several choices that Hashstone should also address:

- Why secp521r1 rather than secp384r1.
- Why not ML-DSA or other lattice-based post-quantum schemes, or SLH-DSA.
- Why not support ECDSA.
- Whether opt-in disabling, miner lockdown, or SCRAM should be left to separate work.

TBD: provide Hashstone's position on each.

## Implementation philosophy {#implementation}

We will prepare an implementation of the proposal based upon the Bitcoin Core
repository, and have implementations in
[`rbitcoin`](https://github.com/rbitcoin-org/rbitcoin) and
[Libbitcoin](https://github.com/libbitcoin/libbitcoin-system) as well.

## Links

- [`bitcoin-hashcover/bitcoin`](https://github.com/bitcoin-hashcover/bitcoin/tree/p2mr-checkshrincs):
  the implementation, a branch of Bitcoin Core
- [`bitcoin-hashcover/bips`](https://github.com/bitcoin/bips/compare/master...bitcoin-hashcover:bips:p2mr-checkshrincs):
  draft BIPs
- [`rbitcoin`](https://github.com/rbitcoin-org/rbitcoin): a second implementation
- [`libsecp521r1`](https://github.com/rbitcoin-org/libsecp521r1): likely 521r curve
  implementation
- [`libbitcoin-system#2242`](https://github.com/libbitcoin/libbitcoin-system/pull/2242):
  Hashstone support in Libbitcoin
- [SHRINCS](https://github.com/SHRINCS/shrincs-bip/blob/main/SHRINCS.md): the
  signature scheme specification
- [Waystone proposal](https://delvingbitcoin.org/t/waystone-bitcoin-cryptography-upgrade-proposal/3789):
  the Delving Bitcoin thread this work responds to
- [hashcover.space](https://hashcover.space): block explorer for SHRINCSnet, the
  Hashstone signet
- [GitHub](https://github.com/bitcoin-hashcover): everything else

## Get involved

If you are an engineer with strong PoW on (or near) a Bitcoin implementation,
we'd love your help editing BIPs, testing implementations, and building
infrastructure.  Get in touch.

::: sigs
- [@reardencode](https://github.com/ReardenCode)
- [@jamesob](https://github.com/jamesob)
- [@jonatack](https://github.com/jonatack)
- [Rijndael](https://github.com/rot13maxi)
- [@portlandhodl](https://github.com/portlandhodl)
- [@elsirion](https://github.com/elsirion)
- [avg_gary](https://github.com/EthnTuttle)
:::
