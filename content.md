---
subtitle: A proposal to safeguard Bitcoin from an ECC break with minimal risk.
updated: Dec 19 2026
---

An important step for Bitcoin is generalizing its security beyond the lifetime of a
single crypto system. While we are not aware of any substantiated evidence for an ECC
break, caution and planning are still reasonable.

**Hashstone** is a proposal that prepares Bitcoin for the possibility of an ECC weakness
in the least invasive way.  It is a subset of [an earlier
proposal](https://delvingbitcoin.org/t/design-for-a-bitcoin-cryptography-upgrade) by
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
   efficiently hide script trees under a hash.
2. [SHRINCS](https://github.com/SHRINCS/shrincs-bip/blob/main/SHRINCS.md)
   signature verification: a compact hash-based signature
   scheme that is quantum-resistant.
   - The specific opcode format and execution semantics are TBD.
3. 521r curve verification: an additional opcode for the 521r curve, likely using
   [`libsecp521r1`](https://github.com/rbitcoin-org/libsecp521r1).
   - The specific opcode format and execution semantics are TBD.

There will be no other major changes included in the proposal.

## Roadmap

- Develop initial implementation and any accompanying BIPs
    - BIPs: [`bitcoin-hashcover/bips`](https://github.com/bitcoin/bips/compare/master...bitcoin-hashcover:bips:p2mr-checkshrincs)
    - Implementation: [`bitcoin-hashcover/bitcoin`](https://github.com/bitcoin-hashcover/bitcoin/tree/p2mr-checkshrincs),
      [`rbitcoin`](https://github.com/rbitcoin-org/rbitcoin)
- Test comprehensively
- Wait for more information / community consensus

## What's wrong with the other proposal? {#whats-wrong}

The authors believe that the first proposal to introduce SHRINCS spending
suffers from a few shortcomings, even after [the restoration of secp256k1](https://delvingbitcoin.org/t/design-for-a-bitcoin-cryptography-upgrade/3338/6).

### The tripwire

The "tripwire" is a complex, novel design with unclear motivations.

Even if secp256k1 suffers a weakness and the tripwire is broken, it doesn't necessarily
mean that secp is useless. On the contrary, the likely case is that even large
amounts can still be kept under that scheme safely, as well as existing systems that
rely on its use like MuSig2 or layer 2 constructs.

The witness size for SHRINCS is very large, making it expensive to use. If the tripwire
falls, users will be forced into that regime in many cases unnecessarily. Scripting
ability with hash-based signatures is also limited.

The tripwire's purpose is also unclear; authors indicate that it is actually just
a motivational tool used to try to get wallet authors to build in SPHINCS
spend paths, rather than actually be used. Yet it represents a concrete mechanism that
could be abused to disable secp256k1 wholly for P2MR coins.

The authors believe that the tripwire approaches a controversial "freeze/burn coins"
style debate that is ultimately separable from new functionality, and best left to
other venues.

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

## Implementation philosophy {#implementation}

We will prepare an implementation of the proposal based upon the Bitcoin Core
repository. We're interested in remaining a minimal, rebaseable code diff until -- and
if -- the proposal is adopted more broadly.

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
- [Original proposal](https://delvingbitcoin.org/t/design-for-a-bitcoin-cryptography-upgrade):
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
- [@giacomozucco](https://github.com/giacomozucco) (for [Bitcoin
  Roots](https://github.com/LuganoPlanB/bitcoin-roots/releases))
:::
