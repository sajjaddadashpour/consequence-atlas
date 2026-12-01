"""Import forgery-v1 modules unchanged (hash-checked). real.py in turn hash-checks archive-depth v2 births.py/armhb2.py."""
import sys, hashlib
V1 = '/workspace/physics/forgery-v1/'
V1_HASH = {'archive.py': 'a047f44a88fec6bd21d1b70e1c2c584a07a3816ac92ecfb0de623009c690945c',
           'forge_gen.py': 'a7ca94f364c7f515b237635823b010346b0f00f4744b54d30baf1bafbc188550',
           'real.py': 'b95a901bdaaf89dce6b3ab578865e8b1802d2a173061f6e8d1c610075552d3cd'}
for _f, _h in V1_HASH.items():
    assert hashlib.sha256(open(V1 + _f, 'rb').read()).hexdigest() == _h, _f
if V1 not in sys.path: sys.path.insert(0, V1)
import archive as AR       # noqa: E402
import forge_gen as FG     # noqa: E402
import real                # noqa: E402  (v1 real Habsburg loader; hash-checked above)
