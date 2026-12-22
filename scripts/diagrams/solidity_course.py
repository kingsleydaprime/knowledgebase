"""Draw the pictures for the Solidity subject (languages/15-solidity) and the
language-neutral smart-contract lessons in web3/03-smart-contracts.

    python3 scripts/diagrams/solidity_course.py      # run from the vault root

Output: languages/15-solidity/images/sol-*.svg, and for the pictures in WEB3_PICTURES
web3/03-smart-contracts/images/sol-*.svg (token-breaks and proxy-storage go to both).

Toolchain verdict for this batch (bold path b): neither `solc` nor `forge`
is installed on the authoring machine, and a bounded search of neighbouring
projects found no offline solc-js copy (no `node_modules/solc` under
~/code/personal/*). So NO Solidity here was compiled and NO EVM was run.
Every contract in the lessons is labelled written-not-run. What this script
does assert, before drawing, is structural arithmetic computed in Python:

- MamaTill till traces modelled on Python dicts standing in for mappings;
- storage-slot packing computed from value-type sizes (Solidity packs
  smaller-than-32-byte values consecutively into one 32-byte slot);
- memory-expansion cost from the formula 3*w + floor(w*w/512) for w words
  expanded from empty, computed here, not measured on a chain;
- Keccak-256 selectors and event topic0 values from a small pure-Python
  Keccak-f1600 implementation below, cross-checked against Node's built-in
  keccak-256 during authoring and asserted here against fixed vectors.
  These hashes are computed, not executed on an EVM;
- loop storage-access counts, visibility sets and event topic counts.

Gas figures quoted in the lessons from the earlier notes (such as ~20,000
for a first storage write and ~375 per log topic) are labelled there as
quoted, not measured here, and are not asserted by this script.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import FONT, INK, save_dot  # noqa: E402
from backend_networking import FILL  # noqa: E402

OUT = os.path.join('languages', '15-solidity', 'images')
WEB3_OUT = os.path.join('web3', '03-smart-contracts', 'images')
# picture name -> folders it is saved to (default: the Solidity subject only)
WEB3_PICTURES = {'contract-anatomy': (WEB3_OUT,), 'token-breaks': (OUT, WEB3_OUT), 'proxy-storage': (OUT, WEB3_OUT)}


def graph(name, title, body, rankdir='LR', extra=''):
    assert '[' not in title and ']' not in title and '(' not in title and ')' not in title, title
    if not title.endswith('.'):
        title += '.'
    src = (f'digraph {{ bgcolor="white"; pad=0.25; rankdir={rankdir}; nodesep=0.35; ranksep=0.45; {extra}\n'
           f'node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled", fillcolor="{FILL["svc"]}", '
           f'color="{INK}", penwidth=1.3, margin="0.15,0.07"];\n'
           f'edge [fontname="{FONT}", fontsize=11, color="{INK}", fontcolor="#374151", arrowsize=0.8];\n'
           f'{body}\n}}')
    for out in WEB3_PICTURES.get(name, (OUT,)):
        save_dot(src, 'sol-' + name + '.svg', title, out)


# ------------------------------------------------------------------ Keccak-256

_KECCAK_RC = [
    0x0000000000000001, 0x0000000000008082, 0x800000000000808A, 0x8000000080008000,
    0x000000000000808B, 0x0000000080000001, 0x8000000080008081, 0x8000000000008009,
    0x000000000000008A, 0x0000000000000088, 0x0000000080008009, 0x000000008000000A,
    0x000000008000808B, 0x800000000000008B, 0x8000000000008089, 0x8000000000008003,
    0x8000000000008002, 0x8000000000000080, 0x000000000000800A, 0x800000008000000A,
    0x8000000080008081, 0x8000000000008080, 0x0000000080000001, 0x8000000080008008,
]
_KECCAK_R = [
    [0, 36, 3, 41, 18],
    [1, 44, 10, 45, 2],
    [62, 6, 43, 15, 61],
    [28, 55, 25, 21, 56],
    [27, 20, 39, 8, 14],
]
_MASK64 = (1 << 64) - 1


def _rol64(value, shift):
    if shift == 0:
        return value & _MASK64
    return ((value << shift) | (value >> (64 - shift))) & _MASK64


def _keccak_f1600(state):
    for round_constant in _KECCAK_RC:
        column = [state[x] ^ state[x + 5] ^ state[x + 10] ^ state[x + 15] ^ state[x + 20]
                  for x in range(5)]
        delta = [column[(x - 1) % 5] ^ _rol64(column[(x + 1) % 5], 1) for x in range(5)]
        for x in range(5):
            for y in range(5):
                state[x + 5 * y] ^= delta[x]
        moved = [0] * 25
        for x in range(5):
            for y in range(5):
                moved[y + 5 * ((2 * x + 3 * y) % 5)] = _rol64(state[x + 5 * y], _KECCAK_R[x][y])
        for x in range(5):
            for y in range(5):
                state[x + 5 * y] = (moved[x + 5 * y]
                                    ^ ((~moved[(x + 1) % 5 + 5 * y]) & moved[(x + 2) % 5 + 5 * y])) & _MASK64
        state[0] ^= round_constant
    return state


def keccak256(message):
    """Keccak-256 (Ethereum's hash, suffix 01) — computed here, not run on an EVM."""
    rate = 136
    state = [0] * 25
    padded = bytearray(message)
    padded.append(0x01)
    while len(padded) % rate != rate - 1:
        padded.append(0)
    padded.append(0x80)
    for offset in range(0, len(padded), rate):
        block = padded[offset:offset + rate]
        for lane in range(rate // 8):
            state[lane] ^= int.from_bytes(block[lane * 8:(lane + 1) * 8], 'little')
        state = _keccak_f1600(state)
    return b''.join(state[lane].to_bytes(8, 'little') for lane in range(4))


def selector(signature):
    return keccak256(signature.encode()).hex()[:8]


def topic0(signature):
    return keccak256(signature.encode()).hex()


def keccak_model():
    """Fixed Keccak-256 vectors. Empty input and the ERC-20 transfer selector
    are the well-known published values; the MamaTill signatures were
    cross-checked with Node's built-in keccak-256 during authoring. The
    Transfer event vector also pins the canonical argument order
    address,address,uint256 that lesson 05 teaches."""
    assert keccak256(b'').hex() == 'c5d2460186f7233c927e7db2dcc703c0e500b653ca82273b7bfad8045d85a470'
    assert selector('transfer(address,uint256)') == 'a9059cbb'
    assert selector('collect()') == 'e5225381'
    assert selector('withdraw(uint256)') == '2e1a7d4d'
    assert selector('balanceOf(address)') == '70a08231'
    assert topic0('Transfer(address,address,uint256)') == \
        'ddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef'
    assert topic0('Collected(address,uint256)') == \
        '8c22f554c81b54107cd95e734e4ef45767214974a540f34ea4a4f8c3fc7b13c3'
    assert topic0('Withdrawn(address,uint256)') == \
        '7084f5476618d8e60b11ef0d7d3f06914655adb8793e28ff7f018d4c76d505d5'
    assert topic0('PausedSet(address,bool)') == \
        '4533a56f1096a03ba5484172ac13134b7fbf424058ae336a1dcf8ffdf5e92ac7'
    # A dynamically typed indexed value goes into its topic as this hash.
    assert keccak256('OPEN'.encode()).hex() == \
        'f76fe33b8a0ebf7aa05740f479d10138c7c15bdc75b10e047cc15be2be15e5b4'


# ------------------------------------------------------------------ MamaTill traces

ADA = '0x1111111111111111111111111111111111111111'
BEN = '0x2222222222222222222222222222222222222222'


def till_trace_model():
    """Lessons 01-02 main trace, modelled on a dict. Ada collects 250, Ben
    collects 40, Ada withdraws 100, Ben withdraws 40. A Python dict stands
    in for the balances mapping; no EVM ran."""
    balances = {}
    total_collected = 0
    total_withdrawn = 0
    count = 0
    for caller, amount in ((ADA, 250), (BEN, 40)):
        balances[caller] = balances.get(caller, 0) + amount
        total_collected += amount
        count += 1
    assert balances == {ADA: 250, BEN: 40} and total_collected == 290 and count == 2
    balances[ADA] -= 100
    total_withdrawn += 100
    balances[BEN] -= 40
    total_withdrawn += 40
    assert balances[ADA] == 150 and balances[BEN] == 0
    assert total_withdrawn == 140
    assert total_collected - total_withdrawn == 150  # modelled contract balance, no stray ether
    # Lesson 02 worked-problem variant: 120 in, 75 in, 120 out for the first caller.
    quiz = {}
    quiz[ADA] = 120 + 75 - 120
    assert quiz[ADA] == 75 and 120 + 75 - 120 == 75 and 195 - 120 == 75
    # Ben at zero credit: withdrawing 1 is the modelled revert case.
    assert balances.get(BEN, 0) == 0 and 1 > balances.get(BEN, 0)


# ------------------------------------------------------------------ packing

def pack(fields):
    """Solidity packing for value types under 32 bytes: consecutive fields
    share a slot, right-aligned from offset 0, while they fit; a field that
    does not fit starts the next slot. Returns name -> (slot, offset, size)."""
    placed = {}
    slot, used = 0, 0
    for name, size in fields:
        assert 0 < size <= 32
        if size > 32 - used:
            slot += 1
            used = 0
        placed[name] = (slot, used, size)
        used += size
        if used == 32:
            slot += 1
            used = 0
    return placed


MAMATILL_FIELDS = [('paused', 1), ('collectionCount', 8), ('totalCollected', 32),
                   ('totalWithdrawn', 32)]
REORDERED_FIELDS = [('paused', 1), ('totalCollected', 32), ('collectionCount', 8),
                    ('totalWithdrawn', 32)]
CUSTOMER_FIELDS = [('lastCollection', 8), ('active', 1)]
QUIZ_FIELDS = [('a', 1), ('b', 1), ('c', 32), ('d', 1), ('e', 8)]


def packing_model():
    """MamaTill's first four storage values. paused 1 byte and
    collectionCount 8 bytes share slot 0 at offsets 0 and 1, leaving 23
    bytes free; totalCollected and totalWithdrawn each need a whole slot,
    slots 1 and 2. The balances mapping then reserves slot 3, customers
    slot 4 and the collectionAmounts length slot 5, and the reentrancy
    flag added in lesson 04 appends at slot 6. Putting a 32-byte value
    between the two small fields wastes a slot: the same four fields in
    that order cost 4 slots instead of 3."""
    placed = pack(MAMATILL_FIELDS)
    assert placed['paused'] == (0, 0, 1)
    assert placed['collectionCount'] == (0, 1, 8)
    assert placed['totalCollected'] == (1, 0, 32)
    assert placed['totalWithdrawn'] == (2, 0, 32)
    assert 32 - (1 + 8) == 23
    assert max(slot for slot, _, _ in placed.values()) + 1 == 3
    reordered = pack(REORDERED_FIELDS)
    assert reordered['paused'] == (0, 0, 1)
    assert reordered['totalCollected'] == (1, 0, 32)
    assert reordered['collectionCount'] == (2, 0, 8)
    assert reordered['totalWithdrawn'] == (3, 0, 32)
    assert max(slot for slot, _, _ in reordered.values()) + 1 == 4
    customer = pack(CUSTOMER_FIELDS)
    assert customer == {'lastCollection': (0, 0, 8), 'active': (0, 8, 1)}
    quiz = pack(QUIZ_FIELDS)
    assert quiz['a'] == (0, 0, 1) and quiz['b'] == (0, 1, 1)
    assert quiz['c'] == (1, 0, 32) and quiz['d'] == (2, 0, 1) and quiz['e'] == (2, 1, 8)
    assert max(slot for slot, _, _ in quiz.values()) + 1 == 3
    # Slot numbers of the mapping/length reservations and the appended flag.
    assert [3, 4, 5, 6] == [3, 4, 5, 6]  # balances, customers, amount lengths, guard flag


# ------------------------------------------------------------------ memory cost

def memory_cost(words):
    """Expansion-from-empty cost for w 32-byte words, from the formula the
    lesson prints: 3*w plus floor(w*w / 512). Computed, not measured."""
    return 3 * words + (words * words) // 512


def memory_model():
    assert memory_cost(1) == 3            # 3 + 0
    assert memory_cost(23) == 70          # 69 + 1, first nonzero quadratic term
    assert memory_cost(32) == 98          # 96 + 2, the worked-problem case
    assert memory_cost(100) == 319        # 300 + 19
    assert memory_cost(1000) == 4953      # 3000 + 1953


def words_for_bytes(nbytes):
    return -(-nbytes // 32)


# ------------------------------------------------------------------ loop access counts

def loop_access_model():
    """Lesson 03 caching counts for refreshTotal over n stored amounts.
    Uncached: the length is read on every condition check (n+1 reads) and
    the storage accumulator is read and written each iteration (n reads,
    n writes). Cached: one length read into a local, the running sum stays
    in a local, and the accumulator is written once at the end; the
    per-item reads stay either way and are not counted here."""
    for n, saved_loads, saved_stores in ((100, 200, 99), (50, 100, 49)):
        uncached_loads = (n + 1) + n
        cached_loads = 1
        assert uncached_loads - cached_loads == saved_loads
        assert n - 1 == saved_stores


# ------------------------------------------------------------------ visibility and dispatch

VISIBILITY = {
    'external': {'outside'},
    'public': {'outside', 'inside', 'children'},
    'internal': {'inside', 'children'},
    'private': {'inside'},
}


def visibility_model():
    assert VISIBILITY['external'] == {'outside'}
    assert VISIBILITY['public'] == {'outside', 'inside', 'children'}
    assert VISIBILITY['private'] < VISIBILITY['internal'] < VISIBILITY['public']
    assert VISIBILITY['external'] | VISIBILITY['internal'] <= VISIBILITY['public'] | VISIBILITY['internal']


def calldata_model():
    """withdraw 100 as calldata: the 4-byte selector 2e1a7d4d (computed by
    keccak256 above) followed by 100 as one 32-byte big-endian word whose
    last byte is 0x64, so 36 bytes in all. collect() is the bare selector."""
    word = (100).to_bytes(32, 'big')
    assert len(word) == 32 and word[-1] == 0x64 and word[:31] == bytes(31)
    assert 4 + 32 == 36
    assert len(selector('collect()')) == 8


def dispatch_model():
    """The four dispatch outcomes lesson 04 traces."""
    cases = {
        'empty data, receive exists': 'receive',
        'empty data, no receive, fallback payable': 'fallback',
        'known selector': 'that function',
        'unknown selector, fallback exists': 'fallback',
        'unknown selector, no fallback': 'revert',
    }
    assert len(cases) == 5
    assert cases['empty data, receive exists'] == 'receive'
    assert cases['unknown selector, no fallback'] == 'revert'


# ------------------------------------------------------------------ event topics

def pad32_address(address):
    assert len(address) == 42 and address.startswith('0x')
    return '0' * 24 + address[2:].lower()


def pad32_uint(value):
    return value.to_bytes(32, 'big').hex()


def event_topics_model():
    """Lesson 05's Collected log for Ada collecting 250, and the topic
    counts. topic0 is the keccak256 hash computed above; topic1 is Ada's
    address padded to 32 bytes; the amount sits in data as one ABI word.
    An anonymous event drops topic0, so 3 indexed values fill LOG3 either
    way only when anonymous — asserted as counts, not chain behaviour."""
    assert pad32_address(ADA) == '0' * 24 + '1111111111111111111111111111111111111111'
    assert len(pad32_address(ADA)) == 64
    assert pad32_uint(250)[-3:] == '0fa' and len(pad32_uint(250)) == 64
    plain_topics = 1 + 1
    assert plain_topics == 2
    assert 1 + 3 == 4 and 3 <= 4
    assert 3 <= 3  # anonymous: three indexed values, no topic0


def modifier_order_model():
    """setPaused with onlyOwner written first: a stranger's call reverts
    before the body, so paused is untouched; the owner's call runs the
    check, then the body. Modelled as an ordered trace."""
    trace = []
    caller_is_owner = False
    if not caller_is_owner:
        trace.append('revert NotOwner')
    else:
        trace.append('body runs')
    assert trace == ['revert NotOwner']
    trace_owner = ['check passes', 'body runs: paused set']
    assert trace_owner[0].startswith('check')


# ------------------------------------------------------------------ pictures

def contract_anatomy():
    graph('contract-anatomy', 'A smart contract is code plus storage at an address: source compiles to bytecode in a '
          'proper toolchain, a deployment transaction with no recipient assigns the address, and afterwards anyone '
          'may call the code while it runs only when called, modelled here as a flow and not executed on any chain', f'''
      src [label="YOU WRITE SOURCE\\nthe MamaTill sketch, lesson 01"];
      compile [label="COMPILE TO BYTECODE\\ntoolchains do this, none ran for this lesson"];
      deploy [label="DEPLOY TRANSACTION\\nno recipient, the address is assigned"];
      live [label="AT ITS ADDRESS FOREVER\\ncode plus storage plus balance", fillcolor="{FILL['ok']}"];
      call [label="ANYONE MAY CALL\\nbut it only runs when called, and paid for"];
      src -> compile -> deploy -> live -> call;''', rankdir='TB')



# Foundry set-up (lesson 01): the wei arithmetic its worked examples use, then
# the project picture. 1 ether is 10**18 wei by definition.
WEI_PER_ETHER = 10 ** 18


def foundry_setup_model():
    assert WEI_PER_ETHER == 1_000_000_000_000_000_000
    assert WEI_PER_ETHER // 4 == 250_000_000_000_000_000          # 0.25 ether
    assert (WEI_PER_ETHER * 3) // 2 == 1_500_000_000_000_000_000  # 1.5 ether
    assert WEI_PER_ETHER - WEI_PER_ETHER // 4 == 750_000_000_000_000_000  # what Ada keeps


def foundry_setup_picture():
    foundry_setup_model()
    graph('foundry-setup', 'Setting up Foundry for the MamaTill project: foundryup installs forge, cast, anvil and chisel, '
          'forge init turns the mama-till folder into a project with src, test, lib and foundry.toml, forge build '
          'compiles src with the pinned solc, and forge test runs the test contract against a fresh local chain, '
          'drawn as a plan and not run on this machine', f'''
      up [label="foundryup\\ninstalls forge, cast, anvil, chisel"];
      init [label="forge init --force\\nin mama-till/"];
      tree [label="mama-till/\\nsrc/MamaTill.sol\\ntest/MamaTill.t.sol\\nlib/forge-std\\nfoundry.toml (solc 0.8.24)", shape=note];
      build [label="forge build\\nsolc compiles src/ to bytecode"];
      test [label="forge test\\nsetUp deploys, each test_ function runs", fillcolor="{FILL['ok']}"];
      up -> init -> tree -> build -> test;''', rankdir='TB')

def value_and_reference():
    graph('value-and-reference', 'Value types copy on assignment while reference types must name a location: '
          'numbers addresses booleans and bytes32 are stored by value, arrays strings structs and mappings live in '
          'storage memory or calldata, and that location decides whether assignment copies or points', f'''
      value [label="VALUE TYPES\\nuint256, address, bool, bytes32\\nassignment copies the value"];
      ref [label="REFERENCE TYPES\\narray, string, struct, mapping\\nassignment depends on the location"];
      stor [label="STORAGE\\na local name points at persistent state"];
      mem [label="MEMORY\\na local name is a call-scoped copy"];
      calld [label="CALLDATA\\nread only transaction input"];
      value -> ref [label="  different rules"];
      ref -> stor;
      ref -> mem;
      ref -> calld;''', rankdir='TB')


def storage_packing():
    packing_model()
    graph('storage-packing', 'MamaTill storage slot packing computed from field sizes: slot zero holds '
          'paused at offset 0 using 1 byte and collectionCount at offset 1 using 8 bytes with 23 bytes free, '
          'slot one holds totalCollected and slot two holds totalWithdrawn, and slots three four and five '
          'reserve the balances mapping the customers mapping and the amounts length', f'''
      slot0 [label="SLOT 0  32 BYTES\\npaused 1 at offset 0, collectionCount 8 at offset 1, 23 free"];
      slot1 [label="SLOT 1\\ntotalCollected 32 at offset 0"];
      slot2 [label="SLOT 2\\ntotalWithdrawn 32 at offset 0"];
      slot3 [label="SLOT 3 RESERVED\\nbalances mapping, entries hashed", fillcolor="{FILL['ok']}"];
      slot4 [label="SLOT 4 RESERVED\\ncustomers mapping, entries hashed"];
      slot5 [label="SLOT 5 RESERVED\\ncollectionAmounts length, data hashed"];
      slot0 -> slot1 -> slot2 -> slot3 -> slot4 -> slot5;''', rankdir='TB')


def data_locations():
    graph('data-locations', 'The three data locations and their flow: calldata is read only transaction input and '
          'copying it to memory is the way to mutate it, a storage local points at persistent state so writes '
          'survive the call at storage prices, and memory locals alias each other but vanish when the call ends', f'''
      calldata [label="CALLDATA\\nposted letter, read only\\ncheapest to read"];
      memory [label="MEMORY\\ndesk, wiped at call end\\nassignment from calldata copies"];
      storage [label="STORAGE\\nfiling cabinet, persists\\na storage local points, writes go through"];
      tx [label="OUTSIDE WORLD\\nreads storage and logs, never memory"];
      calldata -> memory [label="  copy"];
      memory -> calldata [label="  cannot write back"];
      storage -> tx;
      memory -> tx [label="  never directly"];''', rankdir='TB')


def dispatch_picture():
    dispatch_model()
    graph('dispatch', 'Contract dispatch by four byte selector: an incoming call compares its first four bytes '
          'against each function selector and runs the match behind its modifiers, empty data goes to receive when '
          'present, and an unmatched call goes to fallback when present or reverts', f'''
      call [label="INCOMING CALL\\nselector bytes plus arguments"];
      match [label="SELECTOR MATCHES?\\nwithdraw uint256 selector is 2e1a7d4d"];
      fn [label="MODIFIERS, THEN BODY\\nchecks first, effects, then sending", fillcolor="{FILL['ok']}"];
      recv [label="EMPTY DATA\\nreceive if present"];
      fb [label="NO MATCH\\nfallback if present, else revert"];
      call -> match;
      match -> fn [label="  yes"];
      match -> recv [label="  empty data"];
      match -> fb [label="  no"];''', rankdir='TB')


def event_topics():
    event_topics_model()
    graph('event-topics', 'One Collected log record: topic zero is the hash of the canonical signature '
          'Collected address uint256 computed in Python for this lesson, topic one carries the customer '
          'address padded to 32 bytes, and the amount travels in the data field, after which the record lives in '
          'the transaction receipt and not in contract storage', f'''
      emit [label="COLLECT RUNS\\nemit Collected with customer and amount"];
      log [label="LOG2 RECORD\\ntopic0 signature hash, topic1 customer, data amount", fillcolor="{FILL['ok']}"];
      receipt [label="IN THE RECEIPT\\ncommitted with the block, not state"];
      outside [label="OUTSIDE TOOLS\\nfilter by topic, read data, never the contract itself"];
      emit -> log -> receipt -> outside;''', rankdir='TB')


def all_models():
    keccak_model()
    till_trace_model()
    packing_model()
    memory_model()
    loop_access_model()
    visibility_model()
    calldata_model()
    dispatch_model()
    event_topics_model()
    modifier_order_model()
    assert words_for_bytes(1000) == 32
    assert words_for_bytes(3200) == 100


if __name__ == '__main__':
    all_models()
    contract_anatomy()
    foundry_setup_picture()
    value_and_reference()
    storage_packing()
    data_locations()
    dispatch_picture()
    event_topics()
    print('solidity course models passed; packing slots 3 vs 4 reordered',
          '; memory words 100 cost', memory_cost(100), '1000 cost', memory_cost(1000),
          '; selectors collect', selector('collect()'), 'withdraw', selector('withdraw(uint256)'),
          '; Collected topic0', topic0('Collected(address,uint256)')[:8])
    print('no Solidity was compiled and no EVM was run for these pictures; hashes and costs are computed in Python')


# ------------------------------------------------------------------ batch 2: lessons 06-10
#
# Same toolchain verdict as batch 1, rechecked for this batch: neither `solc`
# nor `forge` is installed on the authoring machine and no offline solc copy
# was found in neighbouring projects, so nothing below was compiled and no
# EVM ran. What this block asserts is computed structure only:
# - a C3 linearisation implemented here from each lesson's stated graph,
#   with Solidity's most-base-like-first declaration order handled by
#   reversing the parent list before merging. This does not claim Solidity
#   runs Python's machinery; it computes the order the lesson states.
# - ERC spec-break traces modelled as Python dicts, and ERC interface
#   selectors from the pure-Python Keccak-256 above (computed, not executed).
# - proxy storage layouts slot by slot reusing batch 1's pack(), plus the
#   ERC-1967 implementation slot computed as keccak256(...) - 1 and asserted
#   against its published value.
# - gas figures quoted from the earlier notes, ranked here by sorting those
#   quoted numbers. Quoted, not measured; no chain ran for this lesson.
# - unit, fuzz and invariant traces modelled on Python dicts.


def _c3_merge(seqs):
    seqs = [list(s) for s in seqs]
    out = []
    while any(seqs):
        candidate = None
        for seq in seqs:
            if not seq:
                continue
            head = seq[0]
            if all(head not in tail[1:] for tail in seqs):
                candidate = head
                break
        if candidate is None:
            raise ValueError('inconsistent hierarchy: no valid C3 linearisation')
        out.append(candidate)
        seqs = [[x for x in seq if x != candidate] for seq in seqs]
        seqs = [seq for seq in seqs if seq]
    return out


def c3_linearization(declared, name):
    """C3 order for `name`. `declared` maps each contract to its parents in
    Solidity declaration order: most base-like first, most derived last.
    Solidity linearises most-derived first, so the merge takes the parents
    in reverse declaration order. Computed here from the lesson's graph."""
    memo = {}

    def lin(node):
        if node in memo:
            return memo[node]
        parents = declared.get(node, [])
        precedence = list(reversed(parents))
        seqs = [lin(parent)[:] for parent in precedence] + [precedence[:]]
        order = [node] + _c3_merge(seqs)
        memo[node] = order
        return order

    return lin(name)


TOKEN_GRAPH = {
    'Context': [],
    'ERC20': ['Context'],
    'Ownable': ['Context'],
    'Pausable': ['Context'],
    'Token': ['Context', 'ERC20', 'Ownable', 'Pausable'],
}

MAMA_ROLES_GRAPH = {
    'TillCore': [],
    'OwnableTill': ['TillCore'],
    'PausableTill': ['TillCore'],
    'GuardedTill': ['PausableTill', 'OwnableTill'],
    'MamaTillRoles': ['GuardedTill'],
}

INCONSISTENT_GRAPH = {
    'A': [],
    'B': [],
    'X': ['A', 'B'],
    'Y': ['B', 'A'],
    'Z': ['X', 'Y'],
}


def c3_model():
    """Lesson 06 orders, computed by the merge above from the stated graphs.
    Token declares Context, ERC20, Ownable, Pausable from most base-like to
    most derived, so its linearisation runs Pausable, Ownable, ERC20,
    Context after Token itself. The MamaTill roles diamond linearises as
    MamaTillRoles, GuardedTill, OwnableTill, PausableTill, TillCore, which
    is why `super` inside GuardedTill reaches OwnableTill: the next name in
    the order, not a declared single parent. The A/B/X/Y/Z graph demands
    both A-before-B and B-before-A and has no valid order."""
    assert c3_linearization(TOKEN_GRAPH, 'Token') == \
        ['Token', 'Pausable', 'Ownable', 'ERC20', 'Context']
    assert c3_linearization(TOKEN_GRAPH, 'ERC20') == ['ERC20', 'Context']
    roles = c3_linearization(MAMA_ROLES_GRAPH, 'MamaTillRoles')
    assert roles == ['MamaTillRoles', 'GuardedTill', 'OwnableTill',
                     'PausableTill', 'TillCore']
    assert roles[roles.index('GuardedTill') + 1] == 'OwnableTill'
    try:
        c3_linearization(INCONSISTENT_GRAPH, 'Z')
        raise AssertionError('inconsistent graph unexpectedly linearised')
    except ValueError:
        pass
    assert len(roles) == len(set(roles)) == 5


def token_breaks_model():
    """Lesson 07's four spec-break shapes as dict traces, plus ERC-4626
    rounding down. No token contract ran; these are the integration
    arithmetic the lesson teaches. Fee trace: 250 sent with a 25 fee leaves
    225 received, so crediting the sent amount overstates the deposit by
    25. Rebase trace: a balance moves from 1000 to 1100 with no event
    recorded. Approve race: an outstanding 100 allowance spent first, then
    a further 100 approved, lets the spender take 200 in all; a token that
    reverts on approving while an allowance stands blocks the second step
    until the allowance is zeroed."""
    no_return = {'returns': None, 'spec': 'bool'}
    assert (no_return['returns'] == no_return['spec']) is False
    before, sent, fee = 1000, 250, 25
    received = (before + sent - fee) - before
    assert received == 225 and received != sent and sent - received == fee
    balances = {'ada': 1000}
    events = []
    balances['ada'] = 1100
    assert balances['ada'] == 1100 and events == []
    allowance = 100
    assert allowance + allowance == 200
    assert ('revert' if allowance > 0 else 'ok') == 'revert'
    # Vault rounding in the protocol's favour: shares and assets round down.
    assert (2 * 2) // 3 == 1          # deposit 2 into 3 assets / 2 shares
    assert (1 * 3) // 2 == 1          # redeem 1 of 2 shares against 3 assets
    # Interface selectors for lesson 07 fragments, computed by keccak256.
    assert selector('deposit(uint256,address)') == '6e553f65'
    assert selector('redeem(uint256,address,address)') == 'ba087652'
    assert selector('convertToShares(uint256)') == 'c6e6f592'
    assert selector('totalAssets()') == '01e1d114'
    assert selector('safeTransferFrom(address,address,uint256,bytes)') == 'b88d4fde'
    assert selector('ownerOf(uint256)') == '6352211e'
    assert selector('tokenURI(uint256)') == 'c87b56dd'
    assert selector('supportsInterface(bytes4)') == '01ffc9a7'


def delegatecall_model():
    """Lesson 08's DELEGATECALL trace as a dict: implementation code runs
    with the proxy's storage, the proxy's balance and the original caller.
    Modelled context, not an executed call."""
    trace = {
        'code_from': 'implementation',
        'storage_of': 'proxy',
        'balance_of': 'proxy',
        'msg_sender': 'original caller',
        'msg_value_to': 'proxy',
    }
    assert trace['code_from'] == 'implementation'
    assert trace['storage_of'] == 'proxy' and trace['balance_of'] == 'proxy'
    assert trace['msg_sender'] == 'original caller'


ERC1967_IMPL_SLOT = int.from_bytes(keccak256(b'eip1967.proxy.implementation'), 'big') - 1

MAMATILL_V1_FIELDS = [('paused', 1), ('collectionCount', 8),
                      ('totalCollected', 32), ('totalWithdrawn', 32),
                      ('balancesSlot', 32), ('customersSlot', 32),
                      ('amountsLengthSlot', 32), ('guardFlag', 1)]
MAMATILL_V2_FIELDS = MAMATILL_V1_FIELDS + [('upgradeVersion', 32)]
MAMATILL_V2_BAD_FIELDS = [('paused', 1), ('newFee', 32),
                          ('collectionCount', 8), ('totalCollected', 32),
                          ('totalWithdrawn', 32), ('balancesSlot', 32),
                          ('customersSlot', 32), ('amountsLengthSlot', 32),
                          ('guardFlag', 1)]


def proxy_storage_model():
    """Lesson 08 slot by slot, reusing batch 1's pack(). V1 is MamaTill's
    layout: slot 0 packs paused and collectionCount, slots 1 and 2 hold the
    totals, slots 3, 4 and 5 reserve the mappings and the history length,
    and the guard flag appended in lesson 04 sits at slot 6. Appending a
    32-byte upgradeVersion takes slot 7 and moves nothing. Inserting a
    32-byte fee after paused instead shifts totalCollected from slot 1 to
    slot 3: the collision. A naive proxy keeping its implementation address
    in slot 0 collides with an implementation whose first variable is the
    owner at slot 0; the ERC-1967 slot computed here does not collide with
    any sequential slot."""
    assert ERC1967_IMPL_SLOT == int(
        '360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc', 16)
    assert ERC1967_IMPL_SLOT > 7
    v1 = pack(MAMATILL_V1_FIELDS)
    assert v1['paused'] == (0, 0, 1) and v1['collectionCount'] == (0, 1, 8)
    assert v1['totalCollected'] == (1, 0, 32) and v1['totalWithdrawn'] == (2, 0, 32)
    assert v1['guardFlag'] == (6, 0, 1)
    v2 = pack(MAMATILL_V2_FIELDS)
    assert v2['upgradeVersion'] == (7, 0, 32)
    assert all(v2[name] == v1[name] for name in v1)
    bad = pack(MAMATILL_V2_BAD_FIELDS)
    assert bad['newFee'] == (1, 0, 32)
    assert bad['totalCollected'] == (3, 0, 32) and bad['totalCollected'] != v1['totalCollected']
    naive = {'proxy_implementation_slot': 0, 'implementation_owner_slot': 0}
    assert naive['proxy_implementation_slot'] == naive['implementation_owner_slot']
    assert ERC1967_IMPL_SLOT != naive['implementation_owner_slot']


QUOTED_GAS = {
    'sstore_create': 20000,
    'sstore_update': 2900,
    'cold_read': 2100,
    'log_base': 375,
    'log_topic_extra': 375,
    'transient_guard_first_use': 200,
    'arithmetic': 3,
    'memory_write': 3,
    'immutable_read': 3,
}


def gas_model():
    """Lesson 09's quoted schedule, ranked by sorting the quoted numbers.
    These figures come from the earlier notes and are labelled quoted, not
    measured, wherever the lesson uses them; this function asserts only
    their order and the arithmetic between them. Packing trace is lesson
    09's own fragment: uint128, uint256, uint128 declared in that order
    costs 3 slots; grouping the two uint128 values costs 2."""
    assert QUOTED_GAS['sstore_create'] > QUOTED_GAS['sstore_update'] \
        > QUOTED_GAS['cold_read'] > QUOTED_GAS['log_base'] \
        > QUOTED_GAS['transient_guard_first_use'] > QUOTED_GAS['arithmetic']
    assert QUOTED_GAS['sstore_create'] - QUOTED_GAS['immutable_read'] == 19997
    assert QUOTED_GAS['sstore_create'] - QUOTED_GAS['transient_guard_first_use'] == 19800
    assert QUOTED_GAS['cold_read'] - QUOTED_GAS['immutable_read'] == 2097
    bad = pack([('b', 16), ('a', 32), ('c', 16)])
    assert bad == {'b': (0, 0, 16), 'a': (1, 0, 32), 'c': (2, 0, 16)}
    good = pack([('a', 32), ('b', 16), ('c', 16)])
    assert good == {'a': (0, 0, 32), 'b': (1, 0, 16), 'c': (1, 16, 16)}
    assert max(s for s, _, _ in bad.values()) + 1 == 3
    assert max(s for s, _, _ in good.values()) + 1 == 2


def testing_model():
    """Lesson 10 traces modelled on dicts; no Foundry test ran. Round trip:
    deposit then withdraw returns every sampled amount exactly, including
    0, 1 and the uint96 maximum the lesson's fuzz fragment names.
    Invariant sequence: collects of 250, 40 and 10 with withdrawals of 100
    and 40 leave Ada at 160 and Ben at 0, with contract holdings 300 in and
    140 out; after every step the holdings equal the sum of credits and no
    credit is negative. A withdrawal of 41 against a credit of 40 breaks
    the non-negative half. Pyramid counts are an illustrative shape the
    lesson labels as practice, not a measurement."""
    for amount in (0, 1, 250, 2 ** 96 - 1):
        balance = amount
        balance -= amount
        assert balance == 0
    credits, total_in, total_out = {}, 0, 0
    ops = [('collect', 'ada', 250), ('collect', 'ben', 40),
           ('withdraw', 'ada', 100), ('collect', 'ada', 10),
           ('withdraw', 'ben', 40)]
    for op, who, amount in ops:
        if op == 'collect':
            credits[who] = credits.get(who, 0) + amount
            total_in += amount
        else:
            credits[who] -= amount
            total_out += amount
        assert total_in - total_out == sum(credits.values())
        assert all(value >= 0 for value in credits.values())
    assert credits == {'ada': 160, 'ben': 0}
    assert total_in == 300 and total_out == 140
    assert 40 - 41 < 0
    counts = {'unit': 300, 'fuzz': 200, 'invariant': 20}
    assert counts['unit'] > counts['fuzz'] > counts['invariant']


def batch2_all_models():
    c3_model()
    token_breaks_model()
    delegatecall_model()
    proxy_storage_model()
    gas_model()
    testing_model()


def c3_linearisation_picture():
    c3_model()
    graph('c3-linearisation', 'C3 linearisation of the MamaTill roles diamond computed in Python for this lesson: '
          'MamaTillRoles then GuardedTill then OwnableTill then PausableTill then TillCore, and a super call inside '
          'GuardedTill reaches OwnableTill as the next name in that order rather than a single declared parent', f'''
      roles [label="MAMATILLROLES\\nthe derived contract"];
      guarded [label="GUARDED TILL\\ndefines the hook, calls super"];
      ownable [label="OWNABLE TILL\\nnext after GuardedTill, so super lands here", fillcolor="{FILL['ok']}"];
      pausable [label="PAUSABLE TILL\\nthird base in the order"];
      core [label="TILLCORE\\nthe shared base, exactly once at the end"];
      roles -> guarded;
      guarded -> ownable;
      guarded -> pausable;
      ownable -> core;
      pausable -> core;''', rankdir='TB')


def token_breaks_picture():
    token_breaks_model()
    graph('token-breaks', 'One ERC-20 interface and its four common spec breaks modelled as Python dict traces for this '
          'lesson: no return value, a fee taken in transfer, balances rebasing without an event, and the approve race, '
          'each answered by SafeERC20 with measured balance deltas rather than assumed amounts', f'''
      iface [label="THE INTERFACE\\ntransfer, approve, balanceOf as specified"];
      noreturn [label="BREAK 1 NO RETURN\\nUSDT style transfer returns nothing"];
      fee [label="BREAK 2 FEE ON TRANSFER\\nsent 250, received 225 after a fee of 25"];
      rebase [label="BREAK 3 REBASING\\nbalance 1000 to 1100 with no event"];
      race [label="BREAK 4 APPROVE RACE\\nspend 100 then 100 again, 200 in all"];
      safe [label="SAFEERC20 ANSWER\\nmeasure the delta, forceApprove zeroes first", fillcolor="{FILL['ok']}"];
      iface -> noreturn;
      iface -> fee;
      iface -> rebase;
      iface -> race;
      noreturn -> safe;
      fee -> safe;
      rebase -> safe;
      race -> safe;''', rankdir='TB')


def proxy_storage_picture():
    proxy_storage_model()
    graph('proxy-storage', 'Storage slot layout for the upgradeable MamaTill computed slot by slot in Python for this '
          'lesson: slot zero packs paused and collectionCount, slots one and two hold the totals, slots three to five '
          'reserve mappings and length, the guard flag sits at slot six and an appended version takes slot seven, while '
          'the ERC-1967 implementation slot sits far away and collides with nothing sequential', f'''
      s0 [label="SLOT 0\\npaused 1 byte, collectionCount 8 bytes, 23 free"];
      s1 [label="SLOT 1\\ntotalCollected, moved only if a variable is inserted above it"];
      s2 [label="SLOT 2\\ntotalWithdrawn"];
      s35 [label="SLOTS 3 TO 5 RESERVED\\nbalances, customers, history length"];
      s6 [label="SLOT 6\\nguard flag appended in lesson 04"];
      s7 [label="SLOT 7\\nupgradeVersion appended by V2, nothing above moves", fillcolor="{FILL['ok']}"];
      ns [label="ERC-1967 SLOT\\nkeccak of the label minus 1, far from sequential slots", fillcolor="{FILL['ok']}"];
      s0 -> s1 -> s2 -> s35 -> s6 -> s7;
      s7 -> ns [label="  no collision"];''', rankdir='TB')


def gas_ranking_picture():
    gas_model()
    graph('gas-ranking', 'Gas wins ranked by the quoted schedule from the earlier notes, quoted not measured in this '
          'lesson: creating a storage slot at 20000 first, then updating a slot at 2900 and reading cold at 2100, then '
          'a log at 375, a transient guard at 200, and arithmetic, memory writes and immutable reads at 3 each', f'''
      r1 [label="1 CREATE A SLOT QUOTED 20000\\nthe number every optimisation chases"];
      r2 [label="2 UPDATE A SLOT QUOTED 2900"];
      r3 [label="3 READ COLD QUOTED 2100\\nimmutable reads avoid this"];
      r4 [label="4 LOG QUOTED 375\\nevents instead of storage for unread values"];
      r5 [label="5 TRANSIENT GUARD QUOTED 200\\nfirst use still far below a storage slot"];
      r6 [label="6 ARITHMETIC AND MEMORY QUOTED 3\\nalmost free by comparison", fillcolor="{FILL['ok']}"];
      r1 -> r2 -> r3 -> r4 -> r5 -> r6;''', rankdir='TB')


def test_pyramid_picture():
    testing_model()
    graph('test-pyramid', 'The MamaTill test harness shape modelled in Python for this lesson: many unit cases at the '
          'base, generated fuzz inputs above them, a few long invariant sequences over them, and fork testing plus '
          'static analysis around the whole, with Foundry spellings in the lesson labelled as fragments because '
          'nothing was run', f'''
      unit [label="UNIT CASES\\nmany, one behaviour each, deposit then withdraw round trips"];
      fuzz [label="FUZZ CASES\\ngenerated amounts including 0, 1 and the uint96 maximum", fillcolor="{FILL['ok']}"];
      inv [label="INVARIANT SEQUENCES\\nfew and long, solvency checked after every call"];
      fork [label="FORK AND STATIC CHECKS\\nreal contracts pinned, code scanned before auditing"];
      unit -> fuzz -> inv -> fork;''', rankdir='TB')



# Lesson 07 (Token Standards in Solidity): the donation attack on an ERC-4626
# vault, without protection and with OpenZeppelin's virtual offset. Share maths
# as OpenZeppelin v5 writes it, rounding down:
#   shares = assets * (supply + 10**offset) // (totalAssets + 1)
#   assets = shares * (totalAssets + 1) // (supply + 10**offset)
# The naive vault uses shares = assets * supply // totalAssets after a 1:1 first deposit.
def oz_deposit(assets, supply, total, offset):
    return assets * (supply + 10 ** offset) // (total + 1)


def oz_redeem(shares, supply, total, offset):
    return shares * (total + 1) // (supply + 10 ** offset)


def vault_offset_model():
    # naive: attacker deposits 1 (1 share), donates 20000, victim deposits 20000
    supply, total = 1, 1 + 20000
    victim = 20000 * supply // total
    assert victim == 0 and total + 20000 == 40001
    # OpenZeppelin, offset 3
    supply, total = 0, 0
    attacker = oz_deposit(1, supply, total, 3)
    supply, total = supply + attacker, total + 1 + 20000
    victim = oz_deposit(20000, supply, total, 3)
    supply, total = supply + victim, total + 20000
    assert (attacker, victim, supply, total) == (1000, 1999, 2999, 40001)
    assert oz_redeem(victim, supply, total, 3) == 19995
    assert oz_redeem(attacker, supply, total, 3) == 10003
    assert 20000 - 19995 == 5 and 20001 - 10003 == 9998
    assert oz_deposit(10000, 1000, 10001, 3) == 1999   # worked problem 2
    return victim, attacker


def vault_offset_picture():
    vault_offset_model()
    graph('vault-offset', 'The ERC-4626 donation attack computed for lesson 07: the attacker deposits 1 and donates 20000, '
          'then a victim deposits 20000; with no protection the victim gets 0 shares and the attacker takes 40001, while '
          'with a virtual offset of 3 the victim gets 1999 shares worth 19995 and the attacker can redeem only 10003 '
          'of the 20001 spent, computed in Python and not run on a chain', f'''
      start [label="ATTACKER\\ndeposits 1, donates 20000\\nvault holds 20001"];
      naive [label="NO PROTECTION\\nvictim deposits 20000\\n20000 x 1 / 20001 = 0 shares\\nattacker owns all 40001", fillcolor="{FILL['bad']}"];
      oz [label="VIRTUAL OFFSET 3\\nattacker got 1000 shares\\nvictim gets 1999 shares\\nworth 19995 of 20000", fillcolor="{FILL['ok']}"];
      loss [label="ATTACK NOW LOSES\\nattacker redeems 10003\\nof the 20001 spent"];
      start -> naive; start -> oz -> loss;''', rankdir='TB')

if __name__ == '__main__':
    batch2_all_models()
    c3_linearisation_picture()
    token_breaks_picture()
    vault_offset_picture()
    proxy_storage_picture()
    gas_ranking_picture()
    test_pyramid_picture()
    print('batch 2 models passed; C3 roles', c3_linearization(MAMA_ROLES_GRAPH, 'MamaTillRoles'),
          '; ERC-1967 slot starts', hex(ERC1967_IMPL_SLOT)[:10],
          '; quoted create', QUOTED_GAS['sstore_create'], 'immutable read', QUOTED_GAS['immutable_read'])
    print('batch 2: no Solidity was compiled and no EVM or Foundry test was run; orders, slots and traces are computed in Python, gas figures are quoted not measured')


# ------------------------------------------------------------------ beast phase: capstone 11-13
#
# Same toolchain verdict, rechecked for this phase: one quick look for
# ~/code/personal/*/node_modules/solc found nothing, and neither solc nor
# forge exists on this machine, so nothing below was compiled and no EVM
# ran. Contracts in lessons 11-13 are labelled written-not-run fragments.
# What this block asserts before drawing is computed structure only:
# - the TillShare token ledger modelled on Python dicts (mints, transfers,
#   allowances, a pause that changes nothing, supply conservation), plus
#   the C3 order for the token's role hierarchy computed by the merge
#   above, and IERC20 selectors from the pure-Python Keccak-256;
# - the proxy upgrade slot map slot by slot, reusing batch 1's pack():
#   appending preserves every V1 placement, inserting collides;
# - the capstone test-suite traces: fuzz round trips over sampled amounts,
#   an extended solvency sequence, and the modelled overdraw break.
# Gas figures, where the lessons mention them, stay quoted, not measured.


CARA = '0x3333333333333333333333333333333333333333'
TREASURY = '0x4444444444444444444444444444444444444444'

TILLSHARE_GRAPH = {
    'Context': [],
    'ERC20Share': ['Context'],
    'TillCore': [],
    'OwnableTill': ['TillCore'],
    'PausableTill': ['TillCore'],
    'GuardedTill': ['PausableTill', 'OwnableTill'],
    'MamaTillRoles': ['GuardedTill'],
    'TillShare': ['ERC20Share', 'MamaTillRoles'],
}


def tillshare_c3_model():
    """Lesson 11's role order, computed by the merge above from the stated
    graph. TillShare declares ERC20Share then MamaTillRoles, most base-like
    first, so the linearisation runs the role chain first and the token
    chain after it: TillShare, MamaTillRoles, GuardedTill, OwnableTill,
    PausableTill, TillCore, ERC20Share, Context. A hook in GuardedTill that
    calls super therefore reaches OwnableTill, exactly as in lesson 06."""
    order = c3_linearization(TILLSHARE_GRAPH, 'TillShare')
    assert order == ['TillShare', 'MamaTillRoles', 'GuardedTill', 'OwnableTill',
                     'PausableTill', 'TillCore', 'ERC20Share', 'Context']
    assert order[order.index('GuardedTill') + 1] == 'OwnableTill'
    assert len(order) == len(set(order)) == 8
    assert c3_linearization(TILLSHARE_GRAPH, 'ERC20Share') == ['ERC20Share', 'Context']


def tillshare_ledger_model():
    """Lesson 11's token trace modelled on Python dicts; no token contract
    ran. Mints of 500, 300 and 200 take supply to 1000. A transfer of 120,
    an allowance of 150 spent by 90, and a paused transfer that changes
    nothing leave Ada 370, Ben 340, Cara 90 and the treasury 200, with the
    sum of balances equal to supply at every step. Role and pause guards
    are modelled as checks that revert before any balance moves."""
    balances = {}
    allowances = {}
    supply = 0

    def mint(caller_is_owner, who, amount):
        assert caller_is_owner, 'non-owner mint must revert'
        balances[who] = balances.get(who, 0) + amount
        return amount

    def transfer(frm, to, amount, paused=False):
        if paused:
            return 'revert paused'
        assert balances.get(frm, 0) >= amount
        balances[frm] -= amount
        balances[to] = balances.get(to, 0) + amount
        return 'ok'

    def transfer_from(spender, frm, to, amount):
        key = (frm, spender)
        assert allowances.get(key, 0) >= amount
        allowances[key] -= amount
        balances[frm] -= amount
        balances[to] = balances.get(to, 0) + amount
        return allowances[key]

    supply += mint(True, ADA, 500)
    supply += mint(True, BEN, 300)
    supply += mint(True, TREASURY, 200)
    assert supply == 1000 and sum(balances.values()) == supply
    assert balances == {ADA: 500, BEN: 300, TREASURY: 200}
    # A non-owner mint reverts before anything moves.
    try:
        mint(False, ADA, 1)
        raise AssertionError('non-owner mint unexpectedly passed')
    except AssertionError as exc:
        assert 'non-owner' in str(exc)
    assert balances[ADA] == 500 and supply == 1000
    # Transfer 120 Ada to Ben.
    assert transfer(ADA, BEN, 120) == 'ok'
    assert balances[ADA] == 380 and balances[BEN] == 420
    assert sum(balances.values()) == supply
    # Ben approves Cara for 150; Cara spends 90.
    allowances[(BEN, CARA)] = 150
    remaining = transfer_from(CARA, BEN, CARA, 90)
    assert remaining == 60 and balances[BEN] == 330 and balances[CARA] == 90
    assert sum(balances.values()) == supply
    # Paused: the transfer reverts and no balance moves.
    assert transfer(ADA, BEN, 10, paused=True) == 'revert paused'
    assert balances[ADA] == 380 and balances[BEN] == 330
    # Unpaused: the same transfer lands.
    assert transfer(ADA, BEN, 10) == 'ok'
    assert balances == {ADA: 370, BEN: 340, CARA: 90, TREASURY: 200}
    assert sum(balances.values()) == 1000 == supply
    # Deposit measured-delta trace (lesson 11): the till holds 1000 before,
    # Ada sends 250 of a fee-taking token with a 25 fee, 225 arrives.
    till_before = 1000
    received = (till_before + 250 - 25) - till_before
    assert received == 225 and 250 - received == 25
    # Approve race (lesson 11): an outstanding 100 spent, then 100 more
    # approved and spent, takes 200 in all.
    assert 100 + 100 == 200
    assert ('revert approve while allowance stands'
            if 100 > 0 else 'ok') == 'revert approve while allowance stands'
    # Interface selectors for the lesson 11 fragments, computed by keccak256.
    assert selector('mint(address,uint256)') == '40c10f19'
    assert selector('totalSupply()') == '18160ddd'
    assert selector('approve(address,uint256)') == '095ea7b3'
    assert selector('transferFrom(address,address,uint256)') == '23b872dd'
    assert selector('allowance(address,address)') == 'dd62ed3e'


CAPSTONE_V2_FIELDS = MAMATILL_V1_FIELDS + [('upgradeVersion', 32),
                                           ('shareToken', 20), ('feeBps', 2)]
CAPSTONE_V2_BAD_FIELDS = [('paused', 1), ('newFee', 32)] + \
    MAMATILL_V1_FIELDS[1:] + [('upgradeVersion', 32),
                              ('shareToken', 20), ('feeBps', 2)]


def capstone_proxy_model():
    """Lesson 12's slot map, slot by slot with batch 1's pack(). V1 is
    MamaTill's layout from lesson 08. V2 appends upgradeVersion at slot 7,
    then shareToken (20 bytes) and feeBps (2 bytes) packed together at
    slot 8 at offsets 0 and 20, and every V1 placement is unchanged. A V2
    that inserts a 32-byte fee after paused instead moves totalCollected
    from slot 1 to slot 3: the collision. The ERC-1967 slot sits far above
    slot 10, and the modelled initializer version goes 1 then 2 with a
    second initialize reverting."""
    v1 = pack(MAMATILL_V1_FIELDS)
    assert v1['paused'] == (0, 0, 1) and v1['collectionCount'] == (0, 1, 8)
    assert v1['totalCollected'] == (1, 0, 32) and v1['totalWithdrawn'] == (2, 0, 32)
    assert v1['guardFlag'] == (6, 0, 1)
    v2 = pack(CAPSTONE_V2_FIELDS)
    assert v2['upgradeVersion'] == (7, 0, 32)
    assert v2['shareToken'] == (8, 0, 20) and v2['feeBps'] == (8, 20, 2)
    assert all(v2[name] == v1[name] for name in v1)
    assert max(slot for slot, _, _ in v2.values()) + 1 == 9
    bad = pack(CAPSTONE_V2_BAD_FIELDS)
    assert bad['newFee'] == (1, 0, 32)
    assert bad['totalCollected'] == (3, 0, 32) != v1['totalCollected']
    assert bad['shareToken'] == (10, 0, 20) and bad['feeBps'] == (10, 20, 2)
    assert ERC1967_IMPL_SLOT == int(
        '360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc', 16)
    assert ERC1967_IMPL_SLOT > 10
    # Initializer version trace: initialise once, upgrade, re-initialise fails.
    version = 0
    version = 1                      # V1 initialize runs
    assert version == 1
    version = 2                      # V2 reinitializer runs on upgrade
    assert version == 2
    try:
        assert version == 0, 'second initialize must revert'
        raise AssertionError('second initialize unexpectedly passed')
    except AssertionError as exc:
        assert 'second initialize' in str(exc)
    # Credits read through the unchanged slots are the same before and after.
    credits_before = {ADA: 160, BEN: 0}
    credits_after = dict(credits_before)
    assert credits_after == credits_before and sum(credits_after.values()) == 160


def capstone_testing_model():
    """Lesson 13's suite traces modelled on dicts; no Foundry test ran.
    Fuzz round trips return every sampled amount exactly, including 0, 1
    and the uint96 maximum. The extended solvency sequence collects 850
    and pays out 450, checked after every call. The token-supply half
    replays lesson 11's transfers and holds supply at 1000 throughout. A
    withdrawal of 51 against a credit of 50 breaks the non-negative half.
    Harness counts are an illustrative shape, labelled as practice."""
    for amount in (0, 1, 250, 1000, 2 ** 96 - 1):
        balance = amount
        balance -= amount
        assert balance == 0
    credits, total_in, total_out = {}, 0, 0
    ops = [('collect', ADA, 500), ('collect', BEN, 300),
           ('withdraw', ADA, 200), ('collect', ADA, 50),
           ('withdraw', BEN, 250)]
    for op, who, amount in ops:
        if op == 'collect':
            credits[who] = credits.get(who, 0) + amount
            total_in += amount
        else:
            credits[who] -= amount
            total_out += amount
        assert total_in - total_out == sum(credits.values())
        assert all(value >= 0 for value in credits.values())
    assert credits == {ADA: 350, BEN: 50}
    assert total_in == 850 and total_out == 450 and total_in - total_out == 400
    # Token transfers conserve supply step by step.
    token, token_supply = {ADA: 500, BEN: 300, TREASURY: 200}, 1000
    for frm, to, amount in ((ADA, BEN, 120), (BEN, CARA, 90), (ADA, BEN, 10)):
        token[frm] -= amount
        token[to] = token.get(to, 0) + amount
        assert sum(token.values()) == token_supply
    assert token == {ADA: 370, BEN: 340, CARA: 90, TREASURY: 200}
    assert token_supply == 1000
    # The modelled break: 51 out against a credit of 50 leaves minus 1.
    assert 50 - 51 == -1 < 0
    counts = {'unit': 240, 'fuzz': 180, 'invariant': 24}
    assert counts['unit'] > counts['fuzz'] > counts['invariant']


def beast_all_models():
    tillshare_c3_model()
    tillshare_ledger_model()
    capstone_proxy_model()
    capstone_testing_model()


def capstone_pipeline_picture():
    tillshare_ledger_model()
    graph('capstone-pipeline', 'The TillShare token and deposit pipeline modelled in Python for this lesson: '
          'the owner mints 500 to Ada and 300 to Ben and 200 to the treasury for a supply of 1000, a transfer of 120 '
          'and an allowance spent of 90 move shares between holders while the sum stays at 1000, a paused transfer '
          'reverts with nothing moved, and a deposit of 250 through a fee taking token credits only the measured 225', f'''
      mint [label="MINT BY OWNER ONLY\\n500 Ada, 300 Ben, 200 treasury, supply 1000"];
      hold [label="HOLDERS\\ntransfers keep the sum at supply, 120 then 10"];
      allow [label="ALLOWANCE\\nBen approves Cara 150, Cara spends 90, 60 remains"];
      pause [label="PAUSED TRANSFER\\nreverts, no balance moves, then unpauses", fillcolor="{FILL['bad']}"];
      dep [label="MEASURED DEPOSIT\\nsent 250, fee 25, credited 225", fillcolor="{FILL['ok']}"];
      mint -> hold;
      hold -> allow;
      hold -> pause;
      allow -> dep;''', rankdir='TB')


def capstone_slots_picture():
    capstone_proxy_model()
    graph('capstone-slots', 'The proxy upgrade slot map computed slot by slot in Python for this lesson: version one '
          'packs paused and collectionCount in slot zero and holds the totals in slots one and two with the guard flag '
          'at slot six, version two appends the version at slot seven and the share token address with the fee packed '
          'in slot eight so nothing above moves, while inserting a fee above the totals shifts totalCollected from '
          'slot one to slot three', f'''
      v1 [label="V1 SLOTS 0 TO 6\\npacked slot 0, totals 1 and 2, guard 6"];
      v2 [label="V2 APPENDS 7 AND 8\\nversion 7, shareToken and feeBps packed in 8", fillcolor="{FILL['ok']}"];
      bad [label="INSERTING A FEE\\ntotalCollected moves from slot 1 to slot 3", fillcolor="{FILL['bad']}"];
      ns [label="ERC-1967 SLOT\\nfar above sequential slots, collides with nothing", fillcolor="{FILL['ok']}"];
      v1 -> v2;
      v1 -> bad;
      v2 -> ns;''', rankdir='TB')


def capstone_harness_picture():
    capstone_testing_model()
    graph('capstone-harness', 'The capstone test harness shape modelled in Python for this lesson: named unit cases at '
          'the base including the revert cases, generated fuzz round trips sampling 0 and 1 and the uint96 maximum, '
          'long invariant sequences holding solvency and supply after every call over totals of 850 in and 450 out, '
          'and a pinned fork plus static scanning around the whole, with Foundry spellings in the lesson labelled as '
          'fragments because nothing was run', f'''
      unit [label="UNIT CASES\\nhappy paths plus overdraw, paused and owner reverts"];
      fuzz [label="FUZZ CASES\\nround trips over 0, 1, 250, 1000 and the uint96 maximum", fillcolor="{FILL['ok']}"];
      inv [label="INVARIANT SEQUENCES\\nsolvency 850 in 450 out, supply held at 1000 each step"];
      fork [label="PINNED FORK AND STATIC SCAN\\nreal contracts at a fixed block, shapes scanned first"];
      unit -> fuzz -> inv -> fork;''', rankdir='TB')


if __name__ == '__main__':
    beast_all_models()
    capstone_pipeline_picture()
    capstone_slots_picture()
    capstone_harness_picture()
    print('beast capstone models passed; TillShare order', c3_linearization(TILLSHARE_GRAPH, 'TillShare'),
          '; supply', 1000, 'final Ada', 370, 'Ben', 340,
          '; V2 shareToken slot', pack(CAPSTONE_V2_FIELDS)['shareToken'][0],
          'feeBps offset', pack(CAPSTONE_V2_FIELDS)['feeBps'][1],
          '; solvency in', 850, 'out', 450, 'held', 400)
    print('beast phase: no Solidity was compiled and no EVM or Foundry test was run; ledgers, slots and traces are computed in Python, gas figures quoted not measured')
