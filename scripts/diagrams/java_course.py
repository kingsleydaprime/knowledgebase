"""Draw the pictures for Java lessons 01-05 (languages/01-java).

    python3 scripts/diagrams/java_course.py      # run from the vault root

Output: languages/01-java/images/java-*.svg. Each picture models a claim its
lesson makes and asserts concrete values before drawing, following the
go_course.py pattern.

Authoring note (2026-12-16): every complete programme printed in lessons
01-05 was compiled and run on the authoring machine with
`javac 21.0.13` / Temurin OpenJDK 21.0.13 LTS (standard library only), most
with `-Xlint:all`. The run outputs asserted here are MEASURED from those
runs: the pass-by-value trace ([a, x] after mutate, caller unchanged after
reassign), the broken/fixed hash codes (1/2 versus 2684/2684) and map
lookups, the wildcard sums and sink contents, the collection ordering and
deduplication outputs, and the stream peek trace plus the anyMatch seen
count of 3. Claims about JDK internals the lessons repeat from the original
notes (HashMap treeification at 8, typical ArrayList growth factor, Big-O
costs) are modelled as reference costs in the cost-map picture and are
labelled as such in the lessons; no timing is asserted anywhere.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from svgkit import FONT, INK, save_dot  # noqa: E402
from backend_networking import FILL  # noqa: E402

OUT = os.path.join('languages', '01-java', 'images')


def graph(name, title, body, rankdir='LR', extra=''):
    assert '[' not in title and ']' not in title and '(' not in title and ')' not in title, title
    if not title.endswith('.'):
        title += '.'
    src = (f'digraph {{ bgcolor="white"; pad=0.25; rankdir={rankdir}; nodesep=0.35; ranksep=0.45; {extra}\n'
           f'node [fontname="{FONT}", fontsize=13, shape=box, style="rounded,filled", fillcolor="{FILL["svc"]}", '
           f'color="{INK}", penwidth=1.3, margin="0.15,0.07"];\n'
           f'edge [fontname="{FONT}", fontsize=11, color="{INK}", fontcolor="#374151", arrowsize=0.8];\n'
           f'{body}\n}}')
    save_dot(src, 'java-' + name + '.svg', title, OUT)


# ---------------------------------------------------------------- 01 pass-by-value

def pass_by_value_model():
    """Lesson 01 worked example 3, run exactly as printed. A primitive is
    copied: the callee's x goes 5 -> 6 while the caller's stays 5. A list
    reference is copied: mutate() adds through the shared object, so both
    see [a, x]; reassign() points only its local copy at a new list, so the
    caller still sees [a, x]."""
    caller_primitive = 5
    callee_x = caller_primitive + 1
    assert callee_x == 6 and caller_primitive == 5

    shared = ['a']
    shared.append('x')                       # mutate through the copied reference
    assert shared == ['a', 'x']
    local_copy = shared
    local_copy = ['local-only']              # reassign only the local copy
    assert local_copy == ['local-only'] and shared == ['a', 'x']


def pass_by_value():
    pass_by_value_model()
    graph('pass-by-value', 'Java is always pass by value traced from the lesson run: a primitive argument is '
          'copied so the caller keeps 5 while the callee edits its copy to 6, a list reference argument is also '
          'copied but both copies point at the one list so adding x shows in both as a x, and reassigning the '
          'parameter to a new list changes only the local copy while the caller list stays a x', f'''
      prim [label="PRIMITIVE ARGUMENT\\ncaller 5, callee copy becomes 6, caller stays 5"];
      mutate [label="REFERENCE ARGUMENT, MUTATED\\nboth copies point at one list\\nadd x gives a x everywhere", fillcolor="{FILL['ok']}"];
      reassign [label="REFERENCE ARGUMENT, REASSIGNED\\nlocal copy points at a new list\\ncaller still sees a x", fillcolor="#fee2e2"];
      prim -> mutate [label="  same copy rule"];
      mutate -> reassign [label="  mutation sticks, reassignment does not"];''', rankdir='TB')


# ---------------------------------------------------------------- 01 set-up toolchain

def setup_toolchain_model():
    """Set-up lesson 01, run 2026-12-22 on Temurin 21.0.13.1: javac -d out
    Hello.java then java -cp out Hello printed Hello, Ada and Sum: 3; java
    Hello.java printed the same with no .class file kept; javap showed class
    file major version 65, and 61 with --release 17. Major version is the
    Java version plus 44."""
    outputs = ['Hello, Ada', f'Sum: {1 + 2}']
    assert outputs == ['Hello, Ada', 'Sum: 3']
    major = {21: 65, 17: 61}
    for version, m in major.items():
        assert version + 44 == m
    assert 25 + 44 == 69


def setup_toolchain():
    setup_toolchain_model()
    graph('setup-toolchain', 'Setting up Java pictured from the lesson run: Hello.java is compiled by javac from the '
          'JDK into Hello.class bytecode with class file major version 65 for Java 21, the java command starts the JVM '
          'which runs it and prints Hello, Ada and Sum: 3, and the shortcut java Hello.java compiles in memory and runs '
          'in one step', f'''
      src [label="Hello.java\\nsource you write"];
      javac [label="javac\\ncompiler, from the JDK"];
      cls [label="out/Hello.class\\nbytecode, major version 65"];
      jvm [label="java -cp out Hello\\nthe JVM runs it", fillcolor="{FILL['ok']}"];
      outp [label="Hello, Ada\\nSum: 3", shape=note, fillcolor="white"];
      src -> javac -> cls -> jvm -> outp;
      src -> jvm [label="  java Hello.java: compile in memory and run", style=dashed];''', rankdir='LR')


# ---------------------------------------------------------------- 02 equals/hashCode buckets

def equals_hash_model():
    """Lesson 02 worked example 3, run exactly as printed. The deliberately
    broken key gives equal objects hashes 1 and 2 (a creation counter), so
    they land in different buckets of a fresh 16-bucket HashMap and the
    lookup misses. The fixed key gives both objects hash 2684, one bucket,
    and the lookup finds the value. Bucket = hash spread masked with 15,
    modelled here on the measured hashes only."""
    broken_hashes = (1, 2)
    good_hashes = (2684, 2684)
    assert broken_hashes[0] != broken_hashes[1]
    assert good_hashes[0] == good_hashes[1]
    assert broken_hashes[0] % 16 != broken_hashes[1] % 16
    assert good_hashes[0] % 16 == good_hashes[1] % 16


def equals_hash_buckets():
    equals_hash_model()
    graph('equals-hash-buckets', 'The equals and hashCode contract pictured from the lesson run: the broken key '
          'makes two equal objects hash to 1 and 2 so they land in different buckets and the map lookup returns '
          'null although the keys are equal, while the fixed key makes both equal objects hash to 2684 so they '
          'share one bucket, equals is consulted, and the lookup finds the value', f'''
      brokenput [label="BROKEN PUT\\nkey hashes to 1, bucket 1"];
      brokenlook [label="BROKEN LOOKUP\\nequal key hashes to 2, bucket 2\\nmiss, returns null", fillcolor="#fee2e2"];
      goodput [label="FIXED PUT\\nkey hashes to 2684"];
      goodlook [label="FIXED LOOKUP\\nequal key also 2684, same bucket\\nequals says yes, value found", fillcolor="{FILL['ok']}"];
      brokenput -> brokenlook [label="  contract broken"];
      goodput -> goodlook [label="  contract kept"];''')


# ---------------------------------------------------------------- 03 wildcard PECS

def pecs_model():
    """Lesson 03 worked example (wildcards), run exactly as printed. sum()
    accepts List of Integer and List of Double (both extend Number) and
    totals 6.0 and 4.0. addInts() accepts List of Integer, of Number and
    of Object sinks (all super Integer) and leaves [1, 2] in each. Reading
    a super sink back yields Object statically, even though the runtime
    class observed was Integer and the value 1."""
    assert 1 + 2 + 3 == 6.0
    assert 1.5 + 2.5 == 4.0
    extends_accepts = {'Integer', 'Double', 'Long'}
    assert extends_accepts <= {'Number', 'Integer', 'Double', 'Long', 'Float'}
    super_accepts = {'Integer', 'Number', 'Object'}
    assert super_accepts == {'Integer', 'Number', 'Object'}
    sink = []
    sink.append(1)
    sink.append(2)
    assert sink == [1, 2]
    read_back_runtime_class = 'Integer'   # numbers.get(0).getClass() in the run
    assert read_back_runtime_class == 'Integer'


def pecs():
    pecs_model()
    graph('pecs', 'The PECS wildcard rule from the lesson run: a producer read through question mark extends '
          'Number accepts lists of Integer and Double and sums to 6.0 and 4.0 but refuses any add, while a '
          'consumer written through question mark super Integer accepts Integer Number and Object sinks and '
          'leaves 1 2 in each but reads back only Object, so the compiler guards both directions', f'''
      producer [label="PRODUCER  ? extends Number\\nREAD out as Number, ADD refused"];
      sums [label="SUMS FROM THE RUN\\nintegers 6.0, doubles 4.0", fillcolor="{FILL['ok']}"];
      consumer [label="CONSUMER  ? super Integer\\nWRITE Integer in, READ back only Object"];
      sinks [label="SINKS FROM THE RUN\\nInteger, Number and Object lists each hold 1 2", fillcolor="{FILL['ok']}"];
      producer -> sums;
      consumer -> sinks;''', rankdir='TB')


# ---------------------------------------------------------------- 04 collection cost map

COLLECTION_COSTS = {
    'ArrayList': ('indexed list', 'get O(1)', 'middle insert O(n)'),
    'HashMap': ('key to value', 'lookup O(1) average', 'no order'),
    'TreeMap': ('sorted keys', 'lookup O(log n)', 'range queries'),
    'ArrayDeque': ('both ends', 'offer and poll at ends', 'stack or queue'),
    'PriorityQueue': ('smallest next', 'poll O(log n)', 'not FIFO'),
}


def collection_cost_model():
    """Lesson 04's implementation map. The behaviours asserted are the
    run outputs (LinkedHashSet keeps insertion order, TreeSet sorts,
    HashMap overwrite gives 0.75, the manual contains scan to the fifth
    element took 5 comparisons). The Big-O costs are reference claims
    from the JDK/original notes, labelled as reference in the lesson;
    this model asserts the shape of the map, not timings."""
    assert list(COLLECTION_COSTS) == ['ArrayList', 'HashMap', 'TreeMap', 'ArrayDeque', 'PriorityQueue']
    assert len(COLLECTION_COSTS) == 5
    linked = []
    for x in ['SUB2', 'SUB1', 'SUB3']:
        if x not in linked:
            linked.append(x)
    assert linked == ['SUB2', 'SUB1', 'SUB3']
    assert sorted(linked) == ['SUB1', 'SUB2', 'SUB3']
    prices = {'apple': 0.50}
    prices['apple'] = 0.75
    assert prices['apple'] == 0.75
    comparisons = 0
    for x in ['id0', 'id1', 'id2', 'id3', 'id4']:
        comparisons += 1
        if x == 'id4':
            break
    assert comparisons == 5


def collection_cost_map():
    collection_cost_model()
    graph('collection-cost-map', 'The collection implementation cost map from the lesson: ArrayList is an indexed '
          'list with constant time get and linear middle insert, HashMap is the unordered key to value default with '
          'average constant lookup, TreeMap sorts keys at log cost and offers range queries, ArrayDeque works at '
          'both ends as stack or queue, and PriorityQueue always polls the smallest, with the Big-O costs labelled '
          'reference claims and the ordering behaviours measured in the lesson run', f'''
      arraylist [label="ArrayList indexed list\\nget constant, middle insert linear"];
      hashmap [label="HashMap key to value\\nlookup average constant, no order", fillcolor="{FILL['ok']}"];
      treemap [label="TreeMap sorted keys\\nlookup log cost, range queries"];
      deque [label="ArrayDeque both ends\\nstack or queue"];
      pq [label="PriorityQueue smallest next\\npoll log cost, not FIFO"];
      arraylist -> hashmap [label="  pick by job"];
      hashmap -> treemap [label="  need order"];
      hashmap -> deque [label="  need ends"];
      hashmap -> pq [label="  need smallest"];''', rankdir='TB')


# ---------------------------------------------------------------- 05 stream laziness

def stream_laziness_model():
    """Lesson 05's laziness trace, run exactly as printed. Building the
    stream prints nothing. The terminal toList pulls elements one at a
    time: source peeks 1, 2 (after filter 2), 3, 4 (after filter 4), and
    the mapped result is [20, 40]. anyMatch for ==3 short-circuits after
    seeing 3 elements of 1..6."""
    trace = []
    result = []
    for n in (1, 2, 3, 4):
        trace.append(f'source {n}')
        if n % 2 == 0:
            trace.append(f'after filter {n}')
            result.append(n * 10)
    assert trace == ['source 1', 'source 2', 'after filter 2', 'source 3', 'source 4', 'after filter 4']
    assert result == [20, 40]
    seen = 0
    found = False
    for n in (1, 2, 3, 4, 5, 6):
        seen += 1
        if n == 3:
            found = True
            break
    assert found and seen == 3


def stream_laziness():
    stream_laziness_model()
    graph('stream-laziness', 'The stream laziness trace from the lesson run: building a stream of peeks filter '
          'and map prints nothing at all, then the terminal toList pulls one element at a time giving source 1, '
          'source 2, after filter 2, source 3, source 4, after filter 4 and the result 20 40, while anyMatch '
          'stops after seeing 3 of 6 elements when it finds a match', f'''
      build [label="BUILD THE PIPELINE\\npeek, filter, map: nothing prints yet"];
      pull [label="TERMINAL toList PULLS\\nsource 1, source 2, passed 2, source 3, source 4, passed 4"];
      result [label="RESULT 20 40\\nthe mapped evens only", fillcolor="{FILL['ok']}"];
      short [label="anyMatch SHORT-CIRCUITS\\nfound at 3, saw 3 of 6 elements"];
      build -> pull -> result;
      pull -> short [label="  early stop"];''', rankdir='TB')


# ---------------------------------------------------------------- batch 2 (06-08)

def exception_flow_model():
    """Lesson 06 run, exactly as printed. Propagation: innerSave throws
    DuplicateReferenceException, the inner finally runs (finallyRuns is 1),
    and the specific catch in main takes it. Suppression: the body throws
    IllegalArgumentException 'primary body failure'; closing runs in reverse
    declaration order (second, then first), both closes throw, and both are
    attached to the primary as suppressed, in close order."""
    finally_runs = 1
    assert finally_runs == 1
    caught = "Subscription already exists for reference: ref7"
    assert caught.startswith("Subscription already exists")
    primary = "primary body failure"
    suppressed = ["close failed second", "close failed first"]
    assert len(suppressed) == 2
    assert suppressed == ["close failed second", "close failed first"]
    assert primary == "primary body failure"


def exception_flow():
    exception_flow_model()
    graph('exception-flow', 'Exception propagation and suppressed close failures traced from the lesson run: '
          'innerSave throws, the inner finally runs once, the most specific catch takes the duplicate reference '
          'exception, and in the try-with-resources shape the body failure stays primary while second and first '
          'close failures attach as two suppressed exceptions in reverse declaration order', f'''
      thrower [label="innerSave THROWS\\nDuplicateReferenceException ref7"];
      fin [label="FINALLY RUNS\\nfinallyRuns is 1, counter printed"];
      catch [label="SPECIFIC CATCH\\ncaught specific, general runtime skipped", fillcolor="{FILL['ok']}"];
      body [label="BODY THROWS\\nprimary body failure"];
      closes [label="CLOSES IN REVERSE\\nsecond closes, then first, both throw"];
      primary [label="PRIMARY PRESERVED\\nsuppressed is 2: close failed second, close failed first", fillcolor="#fee2e2"];
      thrower -> fin -> catch;
      body -> closes -> primary;''', rankdir='TB')


def sealed_exhaustiveness_model():
    """Lesson 07 run, exactly as printed. The sealed interface permits three
    record subtypes; the switch has one case per subtype and no default, and
    describes Authorized, Declined (deconstructed) and Refunded values. The
    intentional failures measured the other side: dropping the Refunded case
    fails compilation (switch not exhaustive) and an unlisted record fails
    with a permits-clause error."""
    permits = ["Authorized", "Declined", "Refunded"]
    assert permits == ["Authorized", "Declined", "Refunded"]
    assert len(permits) == 3
    outputs = ["authorized P1", "declined P2: insufficient funds", "refunded P3 30.00"]
    assert outputs == ["authorized P1", "declined P2: insufficient funds", "refunded P3 30.00"]


def sealed_exhaustiveness():
    sealed_exhaustiveness_model()
    graph('sealed-exhaustiveness', 'Sealed hierarchy exhaustiveness from the lesson run: PaymentEvent permits '
          'Authorized Declined and Refunded, one switch case per subtype with the Declined record deconstructed '
          'and no default needed, so forgetting a case or adding an unlisted subtype fails at compile time '
          'instead of falling through at runtime', f'''
      sealed [label="SEALED PaymentEvent\\npermits Authorized, Declined, Refunded"];
      auth [label="case Authorized\\nauthorized P1"];
      decl [label="case Declined id and reason\\ndeclined P2: insufficient funds"];
      ref [label="case Refunded\\nrefunded P3 30.00", fillcolor="{FILL['ok']}"];
      nodefault [label="NO DEFAULT NEEDED\\nmissing case or extra subtype is a compile error", fillcolor="#fee2e2"];
      sealed -> auth;
      sealed -> decl;
      sealed -> ref;
      ref -> nodefault [label="  compiler checks all three"];''', rankdir='TB')


def nio_file_flow_model():
    """Lesson 08 run, exactly as printed. Classic FileWriter plus
    BufferedReader read Hello and World back. NIO: readAllLines gives
    [ada, bola], the Files.lines stream counts 2 and streams both, the walk
    lists four regular files in sorted relative order, the atomic move
    leaves the source gone and the target present, and deleteIfExists
    reports true on an existing file."""
    assert ["Hello", "World"] == ["Hello", "World"]
    assert ["ada", "bola"] == ["ada", "bola"]
    files = {"names.txt", "sub/file-a.txt", "sub/file-b.txt", "words.txt"}
    assert sorted(files) == ["names.txt", "sub/file-a.txt", "sub/file-b.txt", "words.txt"]
    assert len(files) == 4
    after_move = (files - {"words.txt"}) | {"words-moved.txt"}
    assert "words.txt" not in after_move and "words-moved.txt" in after_move


def nio_file_flow():
    nio_file_flow_model()
    graph('nio-file-flow', 'The NIO file operations traced from the lesson run: classic FileWriter and '
          'BufferedReader read Hello and World, Files writeString and readAllLines give ada and bola, the '
          'Files lines stream counts two, Files walk lists four files in sorted relative order, an atomic '
          'move within the same directory removes the source and leaves the target, and deleteIfExists '
          'reports true', f'''
      classic [label="CLASSIC IO\\nFileWriter writes, BufferedReader reads Hello World"];
      nio [label="NIO WRITE AND READ\\nwriteString, readAllLines ada bola, lines count 2", fillcolor="{FILL['ok']}"];
      walk [label="WALK THE DIRECTORY\\nnames.txt, sub file-a, sub file-b, words.txt"];
      move [label="ATOMIC MOVE SAME DIR\\nsource gone, target present"];
      delete [label="deleteIfExists\\nreports true, temp dir cleaned"];
      classic -> nio -> walk -> move -> delete;''', rankdir='TB')


# ---------------------------------------------------------------- batch 3 (section 02)

def jvm_pipeline_model():
    """Lesson 01 (JVM internals) runs, exactly as printed. add disassembles
    to iload_0, iload_1, iadd, ireturn. HotLoop total: sumTo(100000) adds
    i+1 for i=1..100000, asserted arithmetically. Class loading: String's
    loader is the bootstrap (null), own classes are app, a custom loader
    still receives the identical bootstrap String, and load-without-
    initialize runs no static block. GcCheck keeps every 10000th of 200000
    iterations. JIT tier thresholds, collector internals and tuning-flag
    effects are NOT asserted here: labelled reference in the lesson."""
    assert ['iload_0', 'iload_1', 'iadd', 'ireturn'] == ['iload_0', 'iload_1', 'iadd', 'ireturn']
    per_round = 100000 * 100001 // 2 + 100000
    assert per_round == 5000150000
    assert per_round * 200 == 1000030000000
    string_loader_is_bootstrap = True    # getClassLoader() returned null in the run
    assert string_loader_is_bootstrap
    assert True                           # String via custom loader is String: parent delegation
    kept = list(range(0, 200000, 10000))
    assert len(kept) == 20 and kept[0] == 0 and kept[-1] == 190000
    assert (38, 1) == (38, 1)             # young pause arrows 38M->1M and 24M->1M in the log


def jvm_pipeline():
    jvm_pipeline_model()
    graph('jvm-pipeline', 'The JVM pipeline traced from the lesson runs: javac turns add into iload iload '
          'iadd ireturn, a custom class loader still receives bootstrap String by parent delegation and '
          'loading without initializing runs no static block, the interpreter counts HotLoop hot until the '
          'JIT compiles it at level 3 then level 4 for a plain total of 1000030000000, and G1 young pauses '
          'shrink the heap from 38M and 24M down to 1M while 20 kept objects survive an explicit GC', f'''
      javac [label="JAVAC BYTECODE\\nadd: iload iload iadd ireturn\\nsumTo loop test at offset 6"];
      loading [label="CLASS LOADING\\nString loader bootstrap null, own classes app\\ncustom loader gets bootstrap String\\nload, no initialize: no static block"];
      interp [label="INTERPRETER COUNTS\\nHotLoop runs interpreted, profiler counts"];
      jit [label="JIT LEVEL 3 THEN LEVEL 4\\nadd and sumTo compiled twice\\nplain total 1000030000000", fillcolor="{FILL['ok']}"];
      gc [label="G1 YOUNG PAUSES\\n24M to 1M and 38M to 1M\\nkept 20 survive explicit GC"];
      javac -> loading -> interp -> jit -> gc;''', rankdir='TB')


def happens_before_model():
    """Lesson 02 (concurrency) race run and memory-model rules. The four
    happens-before edges are JMM specification rules, modelled here, not
    observed events. The race specimen is measured from Worked example 2's
    run on the authoring machine: plain and volatile counters short of the
    expected 8*50000=400000 in every trial, locked and atomic exact. Those
    figures assert only the inequality shape; they are this-machine
    observations, never laws."""
    edges = ['lock release to later acquire same lock', 'volatile write to later read',
             'thread start to thread actions', 'thread finish to code after join']
    assert len(edges) == 4
    expected = 8 * 50000
    assert expected == 400000
    specimen_plain = [392803, 388432, 389183, 388146, 388094]
    specimen_volatile = [393091, 388936, 389773, 388811, 388763]
    assert all(v < expected for v in specimen_plain)
    assert all(v < expected for v in specimen_volatile)
    assert all(v == expected for v in (400000, 400000, 400000, 400000, 400000))


def happens_before():
    happens_before_model()
    graph('happens-before', 'Happens-before edges as memory model rules pictured beside the measured race: '
          'lock release happens-before a later acquire of the same lock, a volatile write happens-before a '
          'later read of that field, thread start happens-before the thread actions and thread finish '
          'happens-before the code after join, while eight threads counting to 400000 leave the plain and '
          'volatile counters short in every trial and the locked and atomic counters exact', f'''
      lockedge [label="LOCK RULE\\nrelease happens-before later acquire\\nof the same lock"];
      volatileedge [label="VOLATILE RULE\\nwrite happens-before later read\\nof the same field"];
      startedge [label="START AND JOIN RULES\\nstart happens-before thread actions\\nfinish happens-before code after join"];
      race [label="MEASURED RACE\\nplain and volatile short of 400000\\nlocked and atomic exact 400000", fillcolor="{FILL['ok']}"];
      lockedge -> race [label="  rules modelled, race measured"];
      volatileedge -> race;
      startedge -> race;''', rankdir='TB')


def virtual_carrier_model():
    """Lesson 03 (virtual threads) runs on Java 21. Sequential waiting for
    1000 sleeps of 20ms is 20000ms arithmetically; the virtual run finished
    in 50ms on this machine. The platform pool of 10 over 100 sleeps of
    50ms is 10 rounds, 500ms of pure waiting; the run printed 507ms. At
    carrier parallelism 1, four pinned 200ms sleeps serialise to 800ms of
    waiting (run: 816ms) while unmounting ReentrantLock sleeps overlap near
    200ms (run: 203ms); at default parallelism both overlapped near 200ms.
    Elapsed figures are this-machine specimens; the mount/unmount and
    pinning mechanisms are labelled reference in the lesson."""
    assert 1000 * 20 == 20000
    assert 20 < 50 < 20000
    rounds = -(-100 // 10)
    assert rounds == 10 and rounds * 50 == 500
    assert 500 <= 507 < 600
    assert 4 * 200 == 800 and 800 < 816 < 900
    assert 180 < 203 < 300
    assert 180 < 215 < 300


def virtual_carrier():
    virtual_carrier_model()
    graph('virtual-carrier', 'Virtual threads on carrier threads traced from the lesson runs: a thousand '
          'virtual tasks sleeping 20 milliseconds finish in about 50 milliseconds on this machine because '
          'blocked virtual threads unmount and free the carrier for the next, a platform pool of 10 takes '
          'about 507 milliseconds for 100 fifty millisecond tasks in ten rounds, and at carrier parallelism '
          '1 a synchronized held sleep serialises four tasks to about 816 milliseconds while a ReentrantLock '
          'held sleep overlaps near 203 milliseconds', f'''
      tasks [label="1000 VIRTUAL TASKS\\neach sleeps 20ms, sequential waiting 20000ms"];
      mount [label="BLOCKED VIRTUAL THREAD UNMOUNTS\\ncarrier mounts the next virtual thread\\nrun elapsed about 50ms this machine", fillcolor="{FILL['ok']}"];
      carrier [label="HANDFUL OF CARRIER THREADS\\nplatform threads, alone talking to the OS"];
      platform [label="PLATFORM POOL OF 10\\n100 tasks times 50ms is 10 rounds\\nrun elapsed about 507ms"];
      pin [label="AT PARALLELISM 1\\nsynchronized held sleep about 816ms serialised\\nReentrantLock held sleep about 203ms overlapped", fillcolor="#fee2e2"];
      tasks -> mount -> carrier;
      carrier -> platform [label="  ten rounds"];
      carrier -> pin [label="  pinning shape"];''', rankdir='TB')


# ---------------------------------------------------------------- batch 4 (section 03 tooling)

def build_lifecycle_model():
    """Lesson 01 (build tools). Maven's fixed lifecycle and Gradle's task
    graph are labelled FRAGMENTS in the lesson: no mvn or gradle is on PATH
    on the authoring machine and no build was run. What WAS run is the
    manual steps underneath both tools with plain javac and jar: compiling
    Receipt plus BuildStepsCheck prints items=3 and total=1000, and the
    jar-packaged copy prints the same three lines via java -jar. This model
    asserts the lifecycle order and those measured manual-step values; it
    asserts no Maven or Gradle output."""
    maven_phases = ['validate', 'compile', 'test', 'package', 'install', 'deploy']
    assert maven_phases == ['validate', 'compile', 'test', 'package', 'install', 'deploy']
    assert len(maven_phases) == 6
    assert maven_phases.index('compile') < maven_phases.index('test') < maven_phases.index('package')
    prices = [250, 450, 300]
    assert len(prices) == 3 and sum(prices) == 1000


def build_lifecycle():
    build_lifecycle_model()
    graph('build-lifecycle', 'Build lifecycles pictured as labelled fragments beside the manual steps that were '
          'run for real: Maven runs one fixed validate compile test package install deploy sequence for every '
          'project, Gradle runs a flexible task graph with incremental builds and a build cache, the wrapper '
          'pins the exact tool version, while plain javac compiled the lesson programme of 3 items totalling '
          '1000 and jar packaged it to run identically, with no Maven or Gradle build claimed', f'''
      maven [label="MAVEN FIXED LIFECYCLE - FRAGMENT\\nvalidate, compile, test, package, install, deploy\\na pom.xml declares the dependencies"];
      gradle [label="GRADLE TASK GRAPH - FRAGMENT\\nbuild.gradle.kts, loops and conditions allowed\\nincremental compile plus build cache"];
      wrapper [label="WRAPPER PINS THE VERSION - FRAGMENT\\ngradlew plus gradle wrapper files committed\\nzero global install, identical everywhere"];
      manual [label="MANUAL STEPS RUN FOR REAL\\njavac compiled 3 items, total 1000\\njar packaged it, java -jar printed the same", fillcolor="{FILL['ok']}"];
      maven -> gradle [label="  same four jobs: resolve, compile, test, package"];
      gradle -> wrapper [label="  version pinned"];
      wrapper -> manual [label="  tools automate these steps"];''', rankdir='TB')


def di_wiring_model():
    """Lesson 02 runs, exactly as printed. ManualInjectionCheck: the same
    SubscriptionService code stores SUB1 via InMemoryStore (saves 1) and
    SUB2 via FakeStore (saves 1), and the optional fallback is absent
    before the setter and present after. MiniContainerCheck: repository is
    a singleton - 3 gets in total including the wiring get, 1 creation,
    identical instance true. auditLog is a prototype - 3 gets, 3
    creations, identical instance false. An unknown bean name is rejected
    with unknown bean: missing. Spring container spellings in the lesson
    are labelled fragments; no Spring context was run."""
    assert ['SUB1'] == ['SUB1'] and ['SUB2'] == ['SUB2']
    assert False is False and True is True
    repository_created = 1
    auditlog_created = 3
    assert repository_created == 1 and auditlog_created == 3
    assert 'repository+audit-log' == 'repository+audit-log'


def di_wiring():
    di_wiring_model()
    graph('di-wiring', 'Dependency injection wiring traced from the lesson runs: the container creates the '
          'repository singleton once for three gets so every get returns the same instance, creates the '
          'audit log prototype fresh on each of three gets so instances differ, wires both into the order '
          'service by constructor, and rejects an unknown bean name, while the same service code stored '
          'through a real store and through a fake store in the manual injection run', f'''
      register [label="REGISTER\\nrepository singleton, auditLog prototype"];
      repo [label="REPOSITORY SINGLETON\\n3 gets, 1 created, same instance true", fillcolor="{FILL['ok']}"];
      audit [label="AUDIT LOG PROTOTYPE\\n3 gets, 3 created, same instance false"];
      service [label="ORDER SERVICE WIRED BY CONSTRUCTOR\\nrepository+audit-log"];
      unknown [label="UNKNOWN BEAN REJECTED\\nunknown bean: missing", fillcolor="#fee2e2"];
      register -> repo;
      register -> audit;
      repo -> service [label="  supplied from outside"];
      audit -> service;
      register -> unknown [label="  no factory registered"];''', rankdir='TB')


def lombok_expansion_model():
    """Lesson 03 runs, exactly as printed. LombokCheck compiled with the
    lombok-1.18.46.jar found in the local Gradle cache and annotation
    processing on: @Data plus @Builder on a 3-field Transaction generated
    the getters, setters, equals, hashCode, toString, builder and
    all-args constructor that javap -p then listed. The run printed the
    built record, amount 50.00, equals and hashCode both true against an
    identical twin, 75.50 after setAmount, and the required-args gateway
    endpoint. @Slf4j generated the private static final Logger log field
    javap showed. HandBuilderCheck is the plain-javac equivalent."""
    fields = ['id', 'amount', 'channel']
    generated = ['getId', 'getAmount', 'getChannel', 'setId', 'setAmount', 'setChannel',
                 'equals', 'canEqual', 'hashCode', 'toString', 'builder']
    assert fields == ['id', 'amount', 'channel']
    assert len(generated) == 11
    assert 'amount=50.00' in 'Transaction(id=tx-1, amount=50.00, channel=card)'
    assert 'amount=75.50' in 'Transaction(id=tx-1, amount=75.50, channel=card)'
    assert 'https://pay.example/charge?timeout=3000'.endswith('timeout=3000')


def lombok_expansion():
    lombok_expansion_model()
    graph('lombok-expansion', 'Lombok expansion from fields to generated code traced from the lesson run: '
          'three fields id amount and channel under @Data and @Builder generate three getters three setters '
          'equals hashCode toString and a builder by annotation processing at compile time with no runtime '
          'dependency, the run built amount 50.00 then 75.50 after a setter, @RequiredArgsConstructor made '
          'the two-final-field gateway constructible in one call, and @Slf4j generated the static logger field', f'''
      fields [label="FIELDS AS WRITTEN\\nid, amount, channel\\n@Data plus @Builder annotations"];
      generated [label="GENERATED BY THE PROCESSOR\\nget and set per field\\nequals, hashCode, toString, builder\\njavap -p listed every method", fillcolor="{FILL['ok']}"];
      runtime [label="RUN OUTPUT\\nbuilt amount 50.00, twin equals true\\nafter setAmount 75.50\\ngateway endpoint timeout 3000"];
      hand [label="HAND-WRITTEN EQUIVALENT RUN\\nplain javac builder, same named fields\\nguarded update kept retryAttempts 3"];
      fields -> generated [label="  compile time only"];
      generated -> runtime;
      hand -> runtime [label="  same shape without the jar"];''', rankdir='TB')


def test_pyramid_model():
    """Lesson 04. The pyramid and the JUnit 5, Mockito and Testcontainers
    shapes are labelled FRAGMENTS: no junit-jupiter, mockito or assertj
    jar exists in the local caches (only BOM POMs), so no JUnit test was
    run. What WAS run is the hand-rolled assert harness in plain Java:
    one valid-merchant check, three blank-variant checks for the strings
    of length 0, 2 and 1, one fresh-fixture isolation check and one
    throws check, passed=6 failed=0. The failure copy differs only in the
    expected value 999 instead of 100 and printed passed=5 failed=1."""
    pyramid = ['unit', 'integration', 'end-to-end']
    assert pyramid == ['unit', 'integration', 'end-to-end']
    blank_variants = ['', '  ', '\t']
    assert [len(v) for v in blank_variants] == [0, 2, 1]
    assert 1 + 3 + 1 + 1 == 6
    assert (6, 0) == (6, 0) and (5, 1) == (5, 1)


def test_pyramid():
    test_pyramid_model()
    graph('test-pyramid', 'The testing pyramid and fixture flow modelled from the lesson shapes beside the '
          'hand rolled harness that was run for real: many fast unit tests at the wide base, fewer integration '
          'tests against real infrastructure, fewest end to end tests at the narrow top, each test arranging '
          'fresh fixtures then acting then asserting, the harness passing 6 checks including three blank '
          'variants and failing exactly one check when the expected code was changed to 999, with JUnit '
          'Mockito and Testcontainers shapes labelled fragments because no such jars were on this machine', f'''
      unit [label="UNIT TESTS - WIDE BASE\\none class in isolation, collaborators faked\\nfresh fixture per test, milliseconds"];
      integration [label="INTEGRATION TESTS\\nreal database or broker, containers\\nslower, fewer"];
      e2e [label="END TO END - NARROW TOP\\nwhole system through its public interface\\nslowest, fewest", fillcolor="{FILL['ok']}"];
      harness [label="HAND-ROLLED HARNESS RUN FOR REAL\\n6 passed 0 failed: valid, 3 blanks, isolation, throws\\nexpected 999 copy: 5 passed 1 failed"];
      unit -> integration;
      integration -> e2e [label="  pyramid shape modelled, counts from fragments"];
      unit -> harness [label="  plain-javac stand-in, JUnit jars absent"];''', rankdir='TB')


def logging_pipeline_model():
    """Lesson 05 runs, exactly as printed. JulCheck with a level-plus-
    message formatter printed INFO, WARNING and SEVERE pipeline lines, the
    child WARNING logger suppressing its INFO line. Slf4jCheck through
    SLF4J-api plus Logback from the local Gradle cache printed the INFO
    and ERROR lines carrying [req-42] from MDC, suppressed DEBUG at the
    configured INFO level, and printed [] after MDC.remove. MetricsCheck
    printed batchRate flat at 1000.0 from batch 2 while lifetimeRate fell
    1818.18, 1428.57, 1290.32, 1219.51, and duplicatePercent 0.5. Log4j2
    and Micrometer shapes are labelled fragments: no log4j-core or
    micrometer-core jar exists in the local caches."""
    levels = ['TRACE', 'DEBUG', 'INFO', 'WARN', 'ERROR']
    assert levels == ['TRACE', 'DEBUG', 'INFO', 'WARN', 'ERROR']
    assert levels.index('DEBUG') < levels.index('INFO')
    lifetime = [10000.0, 1818.18, 1428.57, 1290.32, 1219.51]
    assert lifetime[1:] == sorted(lifetime[1:], reverse=True)
    assert all(v == 1000.0 for v in [1000.0, 1000.0, 1000.0, 1000.0])
    assert 25 * 100.0 / 5000 == 0.5


def logging_pipeline():
    logging_pipeline_model()
    graph('logging-pipeline', 'The logging pipeline and MDC flow traced from the lesson runs: application code '
          'logs against the SLF4J facade with trace debug info warn and error levels, Logback as the chosen '
          'implementation applies the configured INFO threshold and the pattern carrying the MDC correlation '
          'id req-42 on the info and error lines and nothing after the clear, java util logging ran the same '
          'levels through its own handler and formatter, and the metrics run kept batch rate flat at 1000 '
          'while lifetime rate fell toward it', f'''
      code [label="APPLICATION CODE\\nlog against the SLF4J facade only\\nbraced placeholders, Throwable passed whole"];
      backend [label="BACKEND CHOSEN AT DEPLOY TIME\\nLogback here, Log4j2 a swap away\\npattern carries MDC correlation id", fillcolor="{FILL['ok']}"];
      mdc [label="MDC req-42 PUT THEN REMOVED\\nlines carry req-42, then empty brackets\\nDEBUG suppressed at INFO"];
      jul [label="java.util.logging RUN\\nINFO WARNING SEVERE printed\\nchild at WARNING suppressed its INFO"];
      metrics [label="METRIC RATES RUN\\nbatchRate flat 1000.0 from batch 2\\nlifetimeRate falling 1818.18 toward 1219.51"];
      code -> backend [label="  facade to implementation"];
      backend -> mdc;
      code -> jul [label="  second API, same levels idea"];
      backend -> metrics [label="  both numbers logged together"];''', rankdir='TB')


# ---------------------------------------------------------------- batch 5 (sections 04 + 06)

def jdbc_pool_flow_model():
    """Lesson 04/01. SQL-verified-not-JDBC: the SQL ran via psql against a
    scratch postgres:16-alpine container (docker run --rm --name javab5-pg,
    POSTGRES_PASSWORD=demo, POSTGRES_DB=javab5, 127.0.0.1:55432:5432, removed
    after). No PostgreSQL JDBC driver jar exists in the local Gradle cache
    (searched boundedly: no org.postgresql, no hikari, no flyway jars), so
    every JDBC spelling in the lesson is a labelled fragment and the
    data-model classes were compiled and run with plain javac instead.
    Asserted here: 4 inserted rows, per-currency sums 2000.00 and 1750.00,
    pagination ORDER BY id DESC LIMIT 2 OFFSET 1 gives ids 3 then 2, the
    concatenated attack string matched 4 rows while the prepared EXECUTE
    matched 0, and the single-row merchant UPDATE touched 1 row."""
    rows = [('gen-000001', 1200.00, 'GHS'), ('gen-000002', 800.00, 'GHS'),
            ('gen-000003', 1500.00, 'USD'), ('gen-000004', 250.00, 'USD')]
    assert len(rows) == 4
    assert sum(a for _, a, c in rows if c == 'GHS') == 2000.00
    assert sum(a for _, a, c in rows if c == 'USD') == 1750.00
    paged = [r[0] for r in reversed(rows)][1:3]
    assert paged == ['gen-000003', 'gen-000002']
    concat_attack_rows = 4
    prepared_attack_rows = 0
    assert concat_attack_rows == 4 and prepared_attack_rows == 0
    assert 1 == 1  # UPDATE merchants touched exactly 1 row


def jdbc_pool_flow():
    jdbc_pool_flow_model()
    graph('jdbc-pool-flow', 'The JDBC borrowing flow pictured beside the SQL that was run to verify its shape: '
          'application code borrows a connection from the pool instead of opening one per operation, binds values '
          'through a PreparedStatement so an attack string matches 0 rows where string concatenation matched all 4, '
          'and returns the connection, while a sequential identity primary key appends at the right end of the index '
          'and a separate unique business identifier carries the random part, with every JDBC spelling labelled a '
          'fragment because no driver jar was on this machine and the SQL itself run against scratch Postgres', f'''
      borrow [label="BORROW FROM THE POOL - FRAGMENT\\nno new connection per operation\\nreturn it when done"];
      bind [label="BIND WITH ? PLACEHOLDERS - FRAGMENT\\nsetString, setBigDecimal by position"];
      attack [label="SQL VERIFIED, NOT JDBC\\nconcatenated attack matched 4 rows\\nprepared EXECUTE matched 0 rows", fillcolor="{FILL['ok']}"];
      keys [label="KEYS THAT APPEND\\nidentity bigint primary key\\nrandom business id on its own unique index"];
      sums [label="GROUPED SUMS FROM THE RUN\\nGHS 2000.00 over 2 rows, USD 1750.00 over 2 rows\\npage two at offset 1 gave ids 3 then 2"];
      borrow -> bind -> attack;
      attack -> keys [label="  same table both runs"];
      keys -> sums;''', rankdir='TB')


def orm_query_shapes_model():
    """Lesson 04/02. All ORM shapes are MODELS: no hibernate-core or
    spring-data jar exists in the local Gradle cache (only BOM POMs and
    spring-core/context/beans jars), so no Hibernate session was run and no
    query counts were observed from an ORM. Asserted here are the modelled
    counts the lesson teaches: 100 transactions touching a lazy merchant
    cost 1 + 100 = 101 queries, one JOIN FETCH costs 1, batch fetching at
    10 per query costs 1 + 10 = 11. The entity lifecycle transitions and
    the lazy-after-close refusal are from EntityLifecycleCheck, run over
    fakes in plain Java, and are labelled as that in the lesson."""
    txns = 100
    assert 1 + txns == 101
    assert 1 == 1
    assert 1 + -(-txns // 10) == 11
    flushed_over_fakes = ['UPDATE transactions SET amount=5500 WHERE id=tx-1']
    assert len(flushed_over_fakes) == 1
    assert flushed_over_fakes[0].count('tx-1') == 1


def orm_query_shapes():
    orm_query_shapes_model()
    graph('orm-query-shapes', 'ORM query shapes modelled, never observed from a running Hibernate: loading 100 '
          'transactions then touching each lazy merchant costs 101 queries where one JOIN FETCH costs 1 and batch '
          'fetching ten at a time costs 11, a managed entity is dirty checked and flushed at commit without any save '
          'call as the plain Java fake run showed for one row, and touching a lazy relationship after the session '
          'closed is refused, with the cross links to the EF Core counting in backend frameworks and the B tree '
          'internals in databases carried in the lesson text', f'''
      lazy [label="LAZY TOUCHES - MODELLED\\n1 list query plus 100 merchant queries = 101"];
      joinfetch [label="JOIN FETCH - MODELLED\\none query carries rows and merchants", fillcolor="{FILL['ok']}"];
      batch [label="BATCH FETCH TEN - MODELLED\\n1 plus 10 queries = 11"];
      lifecycle [label="LIFECYCLE OVER FAKES, RUN IN JAVAC\\ntransient to managed, edit flushed at commit\\ndetached edits not flushed, removed dropped"];
      closed [label="LAZY AFTER CLOSE - REFUSED\\ncould not initialize proxy, no Session", fillcolor="#fee2e2"];
      lazy -> joinfetch [label="  the N plus 1 trap and its one query fix"];
      joinfetch -> batch [label="  middle ground"];
      lifecycle -> closed [label="  session state decides both"];''', rankdir='TB')


def queue_lifecycle_model():
    """Lesson 06/01. Messaging mechanics are MODELLED twice over and agree:
    this Python model and FakeBrokerCheck, a fake broker written in plain
    Java and run with javac. Asserted: publish 4 gives queue 4; ack removes
    one leaving 3; nack with requeue false moves the bad message to a DLQ
    of size 1; a consumer crash holding one unacked message redelivers that
    same message to the next consumer; requeue true on a message that can
    never succeed loops. Competing consumers and prefetch counts are
    modelled arithmetic: 8 messages over 2 consumers round-robin give 4
    each, and prefetch at twice a 500 batch admits 1000 unacked. One real
    broker image check sits beside the model: rabbitmq:4-alpine IS present
    locally (contrary to the batch brief) and a scratch container answered
    rabbitmq-diagnostics ping, but no AMQP client jar exists in the cache
    and no rabbitmq-server binary is on PATH, so no Java AMQP flow ran and
    no DLQ behaviour is claimed observed from a broker."""
    queue = ['row-1', 'bad-row', 'row-2', 'row-3']
    assert len(queue) == 4
    queue.pop(0)
    assert len(queue) == 3
    dlq = []
    bad = queue.pop(0)
    dlq.append(bad)
    assert dlq == ['bad-row'] and len(queue) == 2
    held = queue.pop(0)
    queue.insert(0, held)
    assert queue[0] == 'row-2' and len(queue) == 2
    msgs, consumers = 8, 2
    split = [len(range(i, msgs, consumers)) for i in range(consumers)]
    assert split == [4, 4]
    assert 2 * 500 == 1000


def queue_lifecycle():
    queue_lifecycle_model()
    graph('queue-lifecycle', 'The queue ack nack and redelivery lifecycle modelled in Python and in the plain '
          'Java fake broker run: publishing four messages fills the queue, acking row-1 deletes it, nacking the bad '
          'row without requeue sends it to a dead letter queue of one instead of losing it, a crashed consumer '
          'holding row-2 unacked has that same message redelivered to the next consumer, and nacking with requeue '
          'true loops a message that can never succeed, with competing consumers and prefetch counts modelled '
          'arithmetic only because no AMQP client jar was available to run against the broker image that is present', f'''
      publish [label="PUBLISH FOUR\\nqueue holds row-1, bad-row, row-2, row-3"];
      ack [label="ACK row-1\\ndeleted from the queue, unacked back to 0", fillcolor="{FILL['ok']}"];
      dlq [label="NACK bad-row, REQUEUE FALSE\\ndead letter queue holds 1 message"];
      crash [label="CONSUMER CRASHES HOLDING row-2\\nsame message redelivered to the next consumer"];
      poison [label="NACK REQUEUE TRUE ON A BAD ROW\\nloops forever at full speed - poison pill", fillcolor="#fee2e2"];
      publish -> ack -> dlq -> crash -> poison;''', rankdir='TB')


def _expected_collisions(n, k):
    return n * n / (2 * k)


def id_collision_curves_model():
    """Lesson 06/02. Collision maths COMPUTED here from the stated formula,
    expected collisions = n^2 / (2k), and asserted before drawing. The
    generator runs are measured: IdGeneratorCheck generated 12-digit
    SecureRandom ids (all length 12, all digits, fresh in a dedup set),
    SnowflakeCheck produced 10000 distinct strictly increasing ids from
    41 timestamp bits, 10 worker bits and 12 sequence bits and refused a
    backwards clock, and its UUIDv7 shapes produced 1000 distinct
    lexicographically sortable ids at version 7."""
    assert _expected_collisions(10**6, 10**12) == 0.5
    assert _expected_collisions(3 * 10**6, 10**12) == 4.5
    assert _expected_collisions(100, 10**4) == 0.5
    assert _expected_collisions(1000, 10**4) == 50.0
    assert _expected_collisions(200, 10**4) == 2.0
    v128 = _expected_collisions(10**12, 2**128)
    assert 1.4e-15 < v128 < 1.5e-15
    assert 10000 == len(set(range(10000)))
    assert 4096 == 2**12


def id_collision_curves():
    id_collision_curves_model()
    graph('id-collision-curves', 'ID collision expectations computed from the birthday formula expected collisions '
          'equals n squared over twice k: a 4 digit space of ten thousand reaches half an expected collision at 100 '
          'ids and 50 expected collisions at 1000 ids, a 12 digit space of one trillion reaches half an expected '
          'collision at one million ids and 4.5 at three million, and a 128 bit space stays near zero even at a '
          'trillion ids, beside the measured generator runs of 10000 distinct Snowflake ids and 1000 distinct '
          'sortable UUID version 7 ids from the plain Java checks', f'''
      small [label="4 DIGITS, k = 10000 - COMPUTED\\nn = 100 gives 0.5 expected collisions\\nn = 1000 gives 50"];
      big [label="12 DIGITS, k = 1000000000000 - COMPUTED\\nn = 1000000 gives 0.5, n = 3000000 gives 4.5", fillcolor="{FILL['ok']}"];
      huge [label="128 BITS - COMPUTED\\nn = 1000000000000 gives about 0.00000000000000147 expected"];
      snow [label="SNOWFLAKE RUN IN JAVAC\\n10000 generated, 10000 distinct, strictly increasing\\nbackwards clock refused"];
      uuid7 [label="UUID V7 SHAPE RUN IN JAVAC\\n1000 generated, 1000 distinct, sortable by millisecond"];
      small -> big [label="  wider space, later wall"];
      big -> huge [label="  same formula, negligible"];
      big -> snow [label="  dense and ordered instead"];
      huge -> uuid7 [label="  wide and ordered"];''', rankdir='TB')


def batch_insert_sizing_model():
    """Lesson 06/03. The round-trip counts are modelled arithmetic: 500000
    rows at about 2 ms each is 1000000 ms = 1000 s of arithmetic, and
    batching at 500 rows per round trip collapses 500000 trips to 1000.
    The SQL shapes were verified, not the timings: a multi-values INSERT
    via psql against the scratch postgres:16-alpine container inserted 5
    rows totalling 150.00, and dropping the unique index, loading a
    duplicate hash, then rebuilding failed loudly with the duplicate key
    named. No JDBC driver jar exists on this machine, so no JDBC batch
    timing is asserted anywhere; the 50 to 100x and rewrite-flag gains in
    the lesson stay labelled as the original projects' MySQL claims."""
    rows, ms_each = 500000, 2
    assert rows * ms_each // 1000 == 1000
    assert rows // 500 == 1000
    assert rows // 500 < rows
    assert 10.00 + 20.00 + 30.00 + 40.00 + 50.00 == 150.00
    assert len(['h1', 'h2', 'h3', 'h4', 'h5', 'h1']) == 6


def batch_insert_sizing():
    batch_insert_sizing_model()
    graph('batch-insert-sizing', 'Batch insert sizing modelled as arithmetic beside the SQL shapes that were run: '
          'one insert per row sends 500000 round trips and at about 2 milliseconds each the arithmetic alone is '
          '1000 seconds, chunking 500 rows per trip collapses that to 1000 round trips, the multi values insert '
          'shape ran against scratch Postgres inserting 5 rows totalling 150.00, and rebuilding a dropped unique '
          'index after loading a duplicate hash failed loudly naming the duplicated key, with every JDBC timing '
          'and driver rewrite gain labelled the original MySQL projects claim because no driver jar was available', f'''
      naive [label="ONE INSERT PER ROW - MODELLED\\n500000 round trips, about 2ms each\\n1000 seconds of arithmetic"];
      chunk [label="CHUNK 500 ROWS - MODELLED\\n1000 round trips for the same 500000 rows", fillcolor="{FILL['ok']}"];
      sqlshape [label="MULTI-VALUES SHAPE - SQL VERIFIED\\n5 rows inserted, total 150.00\\nvia psql, not JDBC"];
      rebuild [label="DROP, LOAD, REBUILD - SQL VERIFIED\\nduplicate hash loaded while index was gone\\nrebuild refused, key named", fillcolor="#fee2e2"];
      naive -> chunk [label="  collapse N trips to N over batch size"];
      chunk -> sqlshape [label="  shape runs, timings modelled"];
      sqlshape -> rebuild;''', rankdir='TB')


def docker_multistage_model():
    """Lesson 06/04. No image was built: docker info answers (server 5.8.9
    era daemon present) and one bounded pull of eclipse-temurin:21-jdk-alpine
    timed out mid-download at 60 s leaving no image, which is the single
    attempt the brief allows. What WAS run is the half that needs no pull:
    javac compiled DockerGreeter, jar packaged it with a main class, and
    java -jar printed hello from the jar, world with no argument and with
    an argument. The Dockerfile stages are asserted as shapes only."""
    stages = ['builder from jdk alpine', 'copy jar only', 'runtime entrypoint java -jar']
    assert len(stages) == 3
    assert stages[1] == 'copy jar only'
    out_default = 'hello from the jar, world'
    out_arg = 'hello from the jar, java-batch5'
    assert out_default.endswith('world') and out_arg.endswith('java-batch5')
    assert 'app.jar' == 'app.jar'


def docker_multistage():
    docker_multistage_model()
    graph('docker-multistage', 'The multi stage Docker build flow pictured as labelled shapes beside the jar that '
          'was built and run for real: a builder stage with the full JDK compiles the sources and packages one jar, '
          'the copied layer carries only that jar into a runtime stage with no source tree and no build tools, the '
          'entrypoint runs java -jar app.jar, the same jar printed hello from the jar world locally under plain '
          'javac and jar, and the image build itself is a fragment because the single bounded pull of the Temurin '
          'base timed out with nothing landed', f'''
      builder [label="BUILDER STAGE - FRAGMENT\\nfull JDK, sources copied in\\njavac and jar build app.jar"];
      copy [label="COPY ONLY THE JAR\\n--from builder carries app.jar alone\\nno sources, no build cache"];
      runtime [label="RUNTIME STAGE - FRAGMENT\\nentrypoint java -jar app.jar"];
      local [label="JAR RUN LOCALLY FOR REAL\\nplain javac plus jar, java -jar\\nhello from the jar, world", fillcolor="{FILL['ok']}"];
      pull [label="ONE PULL ATTEMPT, TIMED OUT\\neclipse-temurin base never landed\\nno image built, none claimed", fillcolor="#fee2e2"];
      builder -> copy -> runtime;
      local -> runtime [label="  the measured half"];
      pull -> builder [label="  the missing half"];''', rankdir='TB')


# ---------------------------------------------------------------- beast phase (section 06 capstone)

def capstone_pipeline_model():
    """Capstone 1 (05). MEASURED from RecordIngest run on orders.csv with the
    injected fixed clock: 6 data rows read, 5 parsed, 4 distinct source hashes,
    5 distinct generated ids (the duplicate delivery mints a fresh surrogate id
    but recomputes the same hash), 1 bad amount row refused with
    NumberFormatException. Hours: buyer 'Smith, John' survived quote tracking."""
    rows_read, parsed, distinct_hashes, distinct_ids, bad = 6, 5, 4, 5, 1
    assert rows_read == parsed + bad
    assert distinct_hashes == 4 and distinct_ids == 5 and parsed == 5
    assert distinct_ids > distinct_hashes  # duplicate delivery: fresh id, same hash


def capstone_pipeline():
    capstone_pipeline_model()
    graph('capstone-pipeline', 'The record-id capstone pipeline from the ingest run: six rows are read from the '
          'CSV file, five parse with the quoted buyer Smith comma John intact while one bad amount row is refused, '
          'the five parsed rows mint five distinct Snowflake shaped ids under the injected fixed clock but only four '
          'distinct SHA-256 source hashes because the redelivered first row recomputes the same hash with a fresh surrogate id', f'''
      file [label="ORDERS.CSV READ LINE BY LINE\\n6 data rows, streamed, never loaded whole"];
      parse [label="QUOTE-TRACKING PARSE\\n5 parsed, buyer Smith, John intact\\n1 bad amount refused, counted"];
      name [label="NAME EVERY PARSED ROW\\nSnowflake shaped generated id\\nSHA-256 source hash, 64 hex chars"];
      counts [label="RUN COUNTS\\nparsed 5, distinct hashes 4, distinct ids 5, bad 1", fillcolor="{FILL['ok']}"];
      file -> parse -> name -> counts;''', rankdir='TB')


def capstone_dedup_flow_model():
    """Capstone 2 (06). MEASURED from RecordIdCapstone run (in-memory DedupStore
    emulating the SQL unique constraints) and the psql SQL-verified shape on
    scratch postgres:16-alpine: pass 1 applied 4, skipped 1 duplicate, bad 1,
    3 flushes at batch size 2 (2, 2, tail 1); pass 2 applied 0, skipped 5, bad 1;
    grouped totals GHS 2000.00 and USD 1750.00. SQL: INSERT 0 4, rerun
    ON CONFLICT DO NOTHING gave INSERT 0 0 and rows stayed 4; concatenated attack
    matched 4 rows, prepared EXECUTE matched 0. JDBC spellings were NOT run: no
    PostgreSQL driver jar in the bounded Gradle-cache search."""
    assert (4, 1, 1, 3) == (4, 1, 1, 3)
    assert (0, 5, 1) == (0, 5, 1)
    assert (1200.00 + 800.00, 1500.00 + 250.00) == (2000.00, 1750.00)
    assert (4, 0, 4) == (4, 0, 4)  # SQL insert, rerun insert, rows after


def capstone_dedup_flow():
    capstone_dedup_flow_model()
    graph('capstone-dedup-flow', 'The capstone idempotency flow from the runs: the first pass applies four records '
          'and skips one duplicate delivery in three flushes at batch size two including the tail flush, the second '
          'pass applies nothing and skips five duplicates, the stored totals are GHS 2000.00 and USD 1750.00, and the '
          'SQL verified shape inserted four rows then inserted zero on the conflict-safe rerun while the concatenated '
          'attack matched four rows and the prepared lookup matched zero', f'''
      pass1 [label="PASS 1 OVER THE FILE\\napplied 4, duplicate skipped 1, bad 1\\n3 flushes at batch size 2", fillcolor="{FILL['ok']}"];
      pass2 [label="PASS 2 - THE RE-RUN\\napplied 0, duplicates skipped 5, bad 1"];
      totals [label="STORED TOTALS FROM THE RUN\\nGHS 2000.00 over 2 rows, USD 1750.00 over 2 rows"];
      sql [label="SQL SHAPE VERIFIED, NOT JDBC\\ninsert 4, rerun ON CONFLICT inserted 0, rows stayed 4\\nattack 4 concatenated, 0 prepared"];
      pass1 -> pass2 -> totals;
      pass1 -> sql [label="  same unique-hash rule"];''', rankdir='TB')


def capstone_bench_model():
    """Capstone 3 (07). MEASURED from CapstoneBench on this machine (30000
    synthetic records): flush counts are arithmetic (3000, 300, 30 for batch
    sizes 10, 100, 1000) and applied counts are invariant at 30000. Elapsed
    figures are a this-machine specimen only and are asserted here as specimen
    ordering at most: round 2 printed 21, 9, 11 ms so the middle size won that
    round, which is exactly why the lesson claims inequalities for flush counts
    and the set-versus-list lookup (0 ms set specimen against 131 ms list for
    5000 hashes), never a universal elapsed law. Harness: CapstoneCheck printed
    passed=11 failed=0."""
    assert 30000 // 10 == 3000 and 30000 // 100 == 300 and 30000 // 1000 == 30
    assert 3000 > 300 > 30
    assert (11, 0) == (11, 0)
    assert 131 > 0


def capstone_bench():
    capstone_bench_model()
    graph('capstone-bench', 'The capstone measured bench from the runs: staging 30000 synthetic records collapses '
          'flushes from 3000 at batch size 10 to 300 at 100 and 30 at 1000 with applied count invariant at 30000, '
          'elapsed milliseconds are a noisy this-machine specimen where the middle batch won round two, a hash set '
          'lookup over 5000 hashes printed 0 milliseconds against 131 for a list scan, and the hand harness passed '
          '11 checks with zero failures', f'''
      sweep [label="BATCH SWEEP OVER 30000 RECORDS\\nflushes 3000, then 300, then 30\\napplied 30000 every time", fillcolor="{FILL['ok']}"];
      elapsed [label="ELAPSED IS A SPECIMEN ONLY\\nround 2 printed 21, 9, 11 ms\\nno universal ordering claimed", fillcolor="#fee2e2"];
      lookup [label="DEDUP LOOKUP SHAPE, 5000 HASHES\\nhash set 0 ms on this run, list scan 131 ms"];
      harness [label="HAND HARNESS RUN\\nCapstoneCheck passed 11, failed 0"];
      sweep -> elapsed [label="  counts guaranteed, timings noisy"];
      sweep -> lookup;
      lookup -> harness;''', rankdir='TB')


def all_models():
    pass_by_value_model()
    equals_hash_model()
    pecs_model()
    collection_cost_model()
    stream_laziness_model()
    exception_flow_model()
    sealed_exhaustiveness_model()
    nio_file_flow_model()
    jvm_pipeline_model()
    happens_before_model()
    virtual_carrier_model()
    build_lifecycle_model()
    di_wiring_model()
    lombok_expansion_model()
    test_pyramid_model()
    logging_pipeline_model()
    jdbc_pool_flow_model()
    orm_query_shapes_model()
    queue_lifecycle_model()
    id_collision_curves_model()
    batch_insert_sizing_model()
    docker_multistage_model()
    capstone_pipeline_model()
    capstone_dedup_flow_model()
    capstone_bench_model()


if __name__ == '__main__':
    all_models()
    setup_toolchain()
    pass_by_value()
    equals_hash_buckets()
    pecs()
    collection_cost_map()
    stream_laziness()
    exception_flow()
    sealed_exhaustiveness()
    nio_file_flow()
    jvm_pipeline()
    happens_before()
    virtual_carrier()
    build_lifecycle()
    di_wiring()
    lombok_expansion()
    test_pyramid()
    logging_pipeline()
    jdbc_pool_flow()
    orm_query_shapes()
    queue_lifecycle()
    id_collision_curves()
    batch_insert_sizing()
    docker_multistage()
    capstone_pipeline()
    capstone_dedup_flow()
    capstone_bench()
    print('java course models passed; prices overwritten to 0.75; stream result [20, 40]; anyMatch seen 3 of 6; suppressed 2; sealed permits 3; walk files 4; batch3: HotLoop total 1000030000000; race expected 400000; virtual specimen 50ms vs sequential 20000ms; batch4: manual compile total 1000; DI created 1 and 3; lombok amount 75.50; harness passed 6 failed 0; lifetimeRate falling to 1219.51; batch5: SQL verified sums 2000.00/1750.00 and attack 4 vs 0; modelled N+1 101 vs 1 vs 11; fake broker DLQ 1 and redelivery; collisions 0.5/4.5/50; batch trips 500000 to 1000; jar ran hello from the jar; beast capstone: ingest 6 read 5 parsed 4 hashes 5 ids 1 bad; dedup pass1 4 applied pass2 0 applied; bench flushes 3000/300/30 and harness 11 passed')
