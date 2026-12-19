from pathlib import Path
p=Path(__file__).resolve().parent/'core'/'urls.py'
s=p.read_text(encoding='utf-8'); marker='# Smart import V8'
if marker not in s:
    p.with_suffix('.py.v8-backup').write_text(s,encoding='utf-8')
    p.write_text(s+'\n'+marker+'\nfrom .smart_import import preview as smart_preview, commit as smart_commit\nurlpatterns += [path("api/smart-import/preview/", smart_preview), path("api/smart-import/commit/", smart_commit)]\n',encoding='utf-8')
print('Smart import routes installed')
