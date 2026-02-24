import sys
sys.path.insert(0, 'src')
from prettytable import PrettyTable

print('initializing')
t = PrettyTable(['Col1','Col2','Col3'])
print('initial none_format', t.none_format, type(t.none_format))
t.none_format = ''
print('after set', t.none_format, 'global', t._none_format_global)

# add row with None
row_data = ['val1', None, 'val2']
t.add_row(row_data)
print('stored row', t._rows[0], [type(v) for v in t._rows[0]])
for field, value in zip(t.field_names, t._rows[0]):
    print('format', field, repr(value), type(value), '->', t._format_value(field, value))
print('full formatted rows', t._format_rows(t._get_rows(t._get_options({}))))
print('get_string output:\n', t.get_string())
