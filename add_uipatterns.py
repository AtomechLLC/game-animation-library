"""Add the attack tell and enemy status HUD clips from Ostap Dovbush's UI Patterns site to library.json.

Source: https://mumedko.wixsite.com/uipatterns/attack-tells (c) 2022 Ostap Dovbush. Every clip is credited to him
(host `UI Patterns by Ostap Dovbush`) and links back to that page; the entries also cite the page as a reference.

Creates the three Combat UI entries below when they are missing (they are also in taxonomy.txt), downloads each
mapped GIF, converts it to a 400px animated WebP at gifs/<id>-dov-<n>.webp and appends a `gifs` record.
Safe to rerun: clips already present (same media_url) and blocked clips are skipped. Needs curl and ffmpeg.
"""
import json, os, subprocess, tempfile

from blocklist import load, blocked

PAGE = 'https://mumedko.wixsite.com/uipatterns/attack-tells'
HOST = 'UI Patterns by Ostap Dovbush'
MEDIA = 'https://static.wixstatic.com/media/1dde6d_{}~mv2.gif'
JFO, DIV2, BL3 = 'Star Wars Jedi: Fallen Order', 'The Division 2', 'Borderlands 3'

REF = {'title': 'Attack Tells, UI Patterns by Ostap Dovbush', 'url': PAGE, 'source': 'Collection', 'game': '',
       'note': 'HUD warnings and enemy status icons from The Division 2, Jedi: Fallen Order, Borderlands 3 and more, with close-ups'}

# New entries, inserted after the last existing `ui` entry (same order as taxonomy.txt).
NEW = [
 {'id': 'ui.enemy-attack-tell', 'name': 'Enemy Attack Tell', 'category': 'ui', 'subcategory': 'Telegraph',
  'tags': ['telegraph', 'warning', 'readability'], 'example_games': [JFO, DIV2, 'Sekiro'],
  'description': 'A glow, marker or icon on an enemy that warns which attack is coming, such as unblockable, rush or ranged.',
  'also': ['enemies']},
 {'id': 'ui.enemy-armor-bar-break', 'name': 'Enemy Armor Bar & Break', 'category': 'ui', 'subcategory': 'Health',
  'tags': ['armor', 'health', 'bar'], 'example_games': [BL3, DIV2, 'Warframe'],
  'description': 'An armor layer over the health bar that chips away as it is shot and shows a clear moment when it breaks.'},
 {'id': 'ui.enemy-status-intent-icons', 'name': 'Enemy Status & Intent Icons', 'category': 'ui', 'subcategory': 'Status',
  'tags': ['status', 'icon', 'intent'], 'example_games': [DIV2, 'XCOM 2', 'Divinity Original Sin 2'],
  'description': 'Icons over an enemy that report what it is doing or suffering: burning, shocked, healing, raising the alarm.',
  'also': ['enemies']},
]

# animation id -> [(wix media id, game, title)], in the page's section order.
MAP = {
 'ui.enemy-attack-tell': [
  ('2d8e9c7640704013b35d0b93a6cf4276', JFO, 'Unstoppable attack: the enemy flashes red before a strike that cannot be blocked'),
  ('17946141c09a48228b97fb1090095cd5', JFO, 'Shooting attack: a red flash on the shooter just before the bolt is fired'),
  ('e67cb90303f146a785ddd849d86516f5', JFO, 'Shooting attack: a red light marks the enemy about to open fire'),
  ('0dc746d530f94e0a9930b819dc04b08d', DIV2, 'Shooting attack and armor: the enemy card shows its armor and the shot it is about to take'),
 ],
 'ui.enemy-armor-bar-break': [
  ('3b50b4f3f2094cc08d09a0e1d6b5f0a0', BL3, 'Armor reduced: the yellow armor bar drains under fire before the health bar'),
  ('68bb0867f6d74434be332086e2868944', BL3, 'Armor removed: the armor bar empties and the enemy is left with health only'),
  ('fce7d4a2afcb46709667c7aacf076ba0', DIV2, 'Armor removed: the armor segments above a Rusher break off one by one'),
 ],
 'ui.enemy-status-intent-icons': [
  ('27945714a50445fbb0b41775a6a1a6f3', DIV2, 'Fire damage: a burning icon appears over the enemy health bar'),
  ('e437e6eaaa1e41afab9baa4d22d4c270', DIV2, 'Fire damage: the enemy is set alight and its status icon updates'),
  ('490bb66d985b4609ad58899794333f5c', DIV2, 'Enemy shocked: a shock icon over the enemy seen through a scope'),
  ('21076e43dcee4de0ae00dc813d0daff8', DIV2, 'Enemy heal: a healing icon while the enemy restores health'),
  ('4ca3c03564634209aa68af494cb7cd04', DIV2, 'Ability apply: a Controller enemy applies its ability and the icon shows it'),
  ('f4c58bf1bd694c3f82d1a3a9eec19968', DIV2, 'Launching drone, then suppressed: two status icons in a row'),
  ('9630329b0bbf4304a9a5d90e694ec2d0', DIV2, 'Alarm: an icon marks the enemy running to raise the alarm'),
  ('f03e01f3ef774383b25826778094420b', DIV2, 'Many statuses: several status icons stacked over one enemy'),
 ],
 'ui.kill-feed-kill-confirmation': [
  ('630a56efe0a84998aa2f4c3683c9f36a', DIV2, 'Headshot: a skull replaces the enemy player nameplate after a headshot kill'),
 ],
}

# Existing entries that also get the page as a reference.
REF_ALSO = ['enemies.attack-telegraph-windup', 'enemies.unblockable-attack-warning']


def webp(url, out):
    with tempfile.NamedTemporaryFile(suffix='.gif', delete=False) as t:
        subprocess.run(['curl', '-sSfL', url, '-o', t.name], check=True)
        subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', t.name, '-vf', 'scale=400:-1:flags=lanczos',
                        '-loop', '0', '-c:v', 'libwebp', '-quality', '60', '-compression_level', '6', out], check=True)
    os.unlink(t.name)


def main():
    d = json.load(open('library.json', encoding='utf-8'))
    A = d['animations']
    have = {a['id'] for a in A}
    last_ui = max(i for i, a in enumerate(A) if a['category'] == 'ui')
    for n, e in enumerate(x for x in NEW if x['id'] not in have):
        A.insert(last_ui + 1 + n, {**{k: v for k, v in e.items() if k != 'also'}, 'search_query': e['name'] + ' animation video game',
                                   'references': [], 'gifs': [], **({'also': e['also']} if e.get('also') else {})})
    by_id = {a['id']: a for a in A}
    for aid in [*MAP, *REF_ALSO]:
        refs = by_id[aid].setdefault('references', [])
        if PAGE not in {r['url'] for r in refs}:
            refs.append(dict(REF))
    bl = load()
    added = 0
    for aid, clips in MAP.items():
        a = by_id[aid]
        gifs = a.setdefault('gifs', [])
        known = {g.get('media_url') for g in gifs}
        n = sum(1 for g in gifs if '-dov-' in g.get('local', ''))
        for mid, game, title in clips:
            url = MEDIA.format(mid)
            rec = {'page_url': PAGE, 'media_url': url, 'source_url': url}
            if url in known or blocked(bl, rec):
                continue
            local = f'gifs/{aid}-dov-{n}.webp'
            if not os.path.exists(local):
                webp(url, local)
            if blocked(bl, {**rec, 'local': local}):
                os.unlink(local)
                continue
            gifs.append({'page_url': PAGE, 'media_url': url, 'title': title, 'game': game, 'host': HOST,
                         'local': local, 'source_url': url,
                         'screened': {'verdict': 'added', 'confidence': 'high', 'what': title}})
            n += 1
            added += 1
    json.dump(d, open('library.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    print('added', added, 'clips;', len(A), 'entries')


if __name__ == '__main__':
    main()
