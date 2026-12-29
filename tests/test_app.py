import sys; sys.path.insert(0,'agent')
import app
assert app.score({'prize':2500,'cost':0})[1]=='GAS'
assert app.score({'prize':100000,'cost':10})[1]=='SKIP paid'
assert app.connector()['match'] in ('unavailable','connected','available','none','restricted')
print('ok')
