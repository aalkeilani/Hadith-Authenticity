"""Idempotent sync: local 'Hadith Authentication Project' -> Drive folder
18KshwBXKpl9xeUDQPWiPzQqnBb4FTgFM. Creates missing folders/files, updates
size-changed files in place, never deletes. Excludes .git."""
import json, os, subprocess, sys

CLI = '/opt/hatch/bin/hatch_gws_cli'
ROOT_LOCAL = os.path.expanduser('~/workspace/Hadith Authentication Project')
ROOT_DRIVE = '18KshwBXKpl9xeUDQPWiPzQqnBb4FTgFM'
FOLDER_MIME = 'application/vnd.google-apps.folder'

def cli(*args):
    r = subprocess.run([CLI] + list(args), capture_output=True, text=True, timeout=300)
    if r.returncode != 0:
        raise RuntimeError(f'{args[:3]} failed: {r.stderr[:300]}')
    return json.loads(r.stdout) if r.stdout.strip().startswith(('{', '[')) else {}

def list_children(fid):
    out, token = [], None
    while True:
        p = {'q': f"'{fid}' in parents and trashed=false", 'pageSize': 1000,
             'fields': 'files(id,name,size,mimeType),nextPageToken'}
        if token: p['pageToken'] = token
        d = cli('drive', 'files', 'list', '--params', json.dumps(p))
        out += d.get('files', [])
        token = d.get('nextPageToken')
        if not token: return out

def ensure_folder(parent_id, name, cache, existing=None):
    key = (parent_id, name)
    if key in cache: return cache[key]
    for f in ((existing or {}).values() if isinstance(existing, dict) else (existing or [])):
        if f['name'] == name and f['mimeType'] == FOLDER_MIME:
            cache[key] = f['id']
            return f['id']
    fid = cli('drive', 'files', 'create', '--params', '{"ignoreDefaultVisibility":true}',
              '--json', json.dumps({'name': name, 'mimeType': FOLDER_MIME, 'parents': [parent_id]}))['id']
    cache[key] = fid
    return fid

def main():
    stats = {'created': 0, 'updated': 0, 'skipped': 0, 'folders': 0}
    folder_ids = {'': ROOT_DRIVE}
    cache = {}
    # build drive tree map lazily per folder
    drive_children = {}
    def children(fid):
        if fid not in drive_children:
            drive_children[fid] = {f['name']: f for f in list_children(fid)}
        return drive_children[fid]
    for dirpath, dirnames, filenames in os.walk(ROOT_LOCAL):
        dirnames[:] = [d for d in dirnames if d != '.git']
        rel = os.path.relpath(dirpath, ROOT_LOCAL)
        rel = '' if rel == '.' else rel
        if rel not in folder_ids:
            parent_rel, name = os.path.split(rel)
            folder_ids[rel] = ensure_folder(folder_ids[parent_rel], name, cache, children(folder_ids[parent_rel]))
            stats['folders'] += 1
        fid = folder_ids[rel]
        existing = children(fid)
        for fn in filenames:
            lp = os.path.join(dirpath, fn)
            size = os.path.getsize(lp)
            ex = existing.get(fn)
            if ex is None:
                cli('drive', 'files', 'create', '--params', '{"ignoreDefaultVisibility":true}',
                    '--json', json.dumps({'name': fn, 'parents': [fid]}), '--upload', lp)
                stats['created'] += 1
            elif int(ex.get('size', -1)) != size:
                cli('drive', 'files', 'update', '--params', json.dumps({'fileId': ex['id']}), '--upload', lp)
                stats['updated'] += 1
            else:
                stats['skipped'] += 1
    print('SYNC DONE', stats)

if __name__ == '__main__':
    main()
