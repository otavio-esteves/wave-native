#!/usr/bin/env python3
"""Validate the documentation package; this does not build or run Wave."""
from __future__ import annotations

import argparse
import copy
import json
import math
import os
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[2]
SCHEMA_BASE = 'https://wave.invalid/schemas/v1/'
ERRORS: list[str] = []
COUNTS: dict[str, int] = {}


def problem(message: str) -> None:
    ERRORS.append(message)


def unique_object(pairs: list[tuple[str, object]]) -> dict:
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f'duplicate JSON key: {key}')
        result[key] = value
    return result


def reject_constant(value: str) -> None:
    raise ValueError(f'non-finite JSON number: {value}')


def read_json(path: Path):
    return json.loads(path.read_text(encoding='utf-8'),
                      object_pairs_hook=unique_object, parse_constant=reject_constant)


def without_fences(text: str) -> str:
    lines = []
    marker = None
    for line in text.splitlines():
        match = re.match(r'^\s*(`{3,}|~{3,})', line)
        if match:
            token = match.group(1)
            if marker is None:
                marker = token
            elif token[0] == marker[0] and len(token) >= len(marker):
                marker = None
            continue
        if marker is None:
            lines.append(line)
    return '\n'.join(lines)


def project_files(suffix: str):
    # Build trees and SDKs include upstream examples with their own registries and links.
    ignored = {'.git', '.venv', 'build', 'out', 'artifacts', 'deps/cache', 'deps/sdk', 'assets/cooked'}
    for directory, subdirs, files in os.walk(ROOT):
        base = Path(directory)
        subdirs[:] = [d for d in subdirs if (base / d).relative_to(ROOT).as_posix() not in ignored]
        yield from (base / name for name in files if name.endswith(suffix))


def check_markdown() -> None:
    docs = sorted(project_files('.md'))
    links = 0
    for path in docs:
        rel = path.relative_to(ROOT)
        try:
            text = path.read_text(encoding='utf-8')
        except (OSError, UnicodeError) as error:
            problem(f'{rel}: {error}')
            continue
        if not text.endswith('\n'):
            problem(f'{rel}: missing final newline')
        fence = None
        for line in text.splitlines():
            match = re.match(r'^\s*(`{3,}|~{3,})', line)
            if match:
                token = match.group(1)
                if fence is None:
                    fence = token
                elif token[0] == fence[0] and len(token) >= len(fence):
                    fence = None
        if fence is not None:
            problem(f'{rel}: unclosed Markdown fence')
        # Validate local link targets; HTTP contents and heading fragments are not fetched.
        for target in re.findall(r'\[[^\]]*\]\(([^\s)]+)(?:\s+"[^"]*")?\)', without_fences(text)):
            parsed = urlsplit(target)
            if parsed.scheme or target.startswith(('#', '//')):
                continue
            target_path = unquote(parsed.path)
            if not target_path:
                continue
            links += 1
            resolved = (path.parent / target_path).resolve()
            if not resolved.is_relative_to(ROOT):
                problem(f'{rel}: link escapes repository: {target}')
            elif not resolved.exists():
                problem(f'{rel}: missing link target: {target}')
    COUNTS['markdown_files'] = len(docs)
    COUNTS['local_link_targets_checked'] = links


def check_json_and_registry() -> None:
    files = sorted(project_files('.json'))
    for path in files:
        try:
            read_json(path)
        except (OSError, ValueError) as error:
            problem(f'{path.relative_to(ROOT)}: {error}')
    COUNTS['json_files'] = len(files)
    try:
        registry = read_json(ROOT / 'docs/commands.json')
        ids = []
        for command in registry['commands']:
            ids.append(command['id'])
            status = command['status']
            if status not in {'planned', 'implemented', 'verified', 'blocked'}:
                problem(f'command {command["id"]}: unknown status {status}')
            if status in {'implemented', 'verified'}:
                entry = ROOT / command['entrypoint']
                if not entry.is_file():
                    problem(f'command {command["id"]}: implemented entrypoint absent')
            if status == 'verified':
                evidence = command.get('evidence_report')
                if not evidence or not (ROOT / evidence).is_file():
                    problem(f'command {command["id"]}: verified without report')
        if len(ids) != len(set(ids)):
            problem('commands.json: duplicate command IDs')
        catalog = read_json(ROOT / 'deps/catalog.json')
        if catalog.get('catalog_kind') != 'design_candidates_not_build_lock':
            problem('catalog: expected explicit candidate-not-lock status')
        for dep in catalog['dependencies']:
            commit = dep.get('candidate_commit')
            if commit is not None and re.fullmatch('[0-9a-f]{40}', commit) is None:
                problem(f'catalog {dep["id"]}: invalid candidate commit')
    except (OSError, ValueError, KeyError, TypeError) as error:
        problem(f'registry/catalog: {error}')


def semantic_errors(kind: str, data: dict, corpus: dict[str, dict]) -> list[str]:
    errors: list[str] = []

    def check(condition: bool, message: str) -> None:
        if not condition:
            errors.append(message)

    def walk(value, path=''):
        if isinstance(value, dict):
            for key, child in value.items():
                if key == 'orientation_xyzw':
                    check(abs(math.sqrt(sum(n*n for n in child))-1) <= 1e-6,
                          f'{path}/{key}: quaternion must be normalized')
                walk(child, path+'/'+key)
        elif isinstance(value, list):
            for index, child in enumerate(value):
                walk(child, f'{path}/{index}')
        elif isinstance(value, float):
            check(math.isfinite(value), f'{path}: non-finite number')
    walk(data)
    check(data.get('example_only') is True, 'documentation examples must be explicitly synthetic')
    build = data.get('build')
    if build:
        check(not build['dirty'] or build['diff_sha256'] is not None,
              'dirty build requires diff_sha256')
    if kind == 'vehicle':
        wheels = data['wheels']
        ids = [w['id'] for w in wheels]
        roles = [w['role'] for w in wheels]
        check(len(ids) == len(set(ids)), 'wheel IDs must be unique')
        check(set(roles) == {'front_left','front_right','rear_left','rear_right'}, 'four distinct wheel roles required')
        for w in wheels:
            check(w['suspension_min_length_m'] <= w['suspension_max_length_m'], 'invalid suspension travel')
        e = data['engine']
        check(e['idle_rpm'] < e['max_rpm'], 'idle RPM must be below maximum')
        for values, key in [(e['torque_curve'],'rpm'), (data['tires']['longitudinal_friction_curve'],'slip_ratio'), (data['tires']['lateral_friction_curve'],'slip_angle_rad')]:
            xs = [v[key] for v in values]
            check(all(a < b for a,b in zip(xs,xs[1:])), f'{key} curve must be strictly increasing')
        check(e['torque_curve'][0]['rpm'] <= e['idle_rpm'], 'torque curve must cover idle')
        check(e['torque_curve'][-1]['rpm'] >= e['max_rpm'], 'torque curve must cover maximum RPM')
        drive=data['drivetrain']
        byid={w['id']:w for w in wheels}
        check(drive['left_wheel_id'] in byid and drive['right_wheel_id'] in byid, 'drivetrain wheel reference absent')
        check(drive['left_wheel_id'] != drive['right_wheel_id'], 'differential wheels must differ')
        if drive['left_wheel_id'] in byid and drive['right_wheel_id'] in byid:
            check(byid[drive['left_wheel_id']]['role']=='front_left' and byid[drive['right_wheel_id']]['role']=='front_right', 'FWD wheel mapping invalid')
        asset_ids={a['id'] for a in corpus['asset-manifest']['assets']}
        check(data['visual_asset_id'] in asset_ids, 'visual asset ID absent in fixture manifest')
    elif kind == 'map':
        for key in ['surfaces','static_colliders','spawns']:
            ids=[v['id'] for v in data[key]]
            check(len(ids)==len(set(ids)), f'{key}: duplicate ID')
        surfaces={x['id'] for x in data['surfaces']}
        check(all(x['surface_id'] in surfaces for x in data['static_colliders']), 'collider references missing surface')
    elif kind == 'scenario':
        ticks=[x['tick'] for x in data['input_keyframes']]
        check(ticks[0]==0, 'scenario must start at tick 0')
        check(all(a<b for a,b in zip(ticks,ticks[1:])), 'keyframes must strictly increase')
        check(ticks[-1] < data['duration_ticks'], 'keyframe outside duration')
        check(data['map_id']==corpus['map']['id'], 'map ID absent')
        check(data['vehicle_id']==corpus['vehicle']['id'], 'vehicle ID absent')
        check(data['spawn_id'] in {x['id'] for x in corpus['map']['spawns']}, 'spawn ID absent')
    elif kind == 'replay':
        check([x['tick'] for x in data['frames']]==list(range(data['duration_ticks'])), 'replay frames must cover every tick exactly once')
        checkpoints=[x['state_tick'] for x in data['checkpoints']]
        check(all(x<=data['duration_ticks'] for x in checkpoints), 'checkpoint outside replay')
        check(all(a<b for a,b in zip(checkpoints,checkpoints[1:])), 'checkpoint states must strictly increase')
        check(data['initial_scenario_id']==corpus['scenario']['id'], 'initial scenario absent')
        check(data['physics_hz']==corpus['scenario']['physics_hz'], 'replay frequency mismatch')
    elif kind == 'telemetry':
        check(data['vehicle_id']==corpus['vehicle']['id'], 'telemetry vehicle absent')
        if data['state_tick']==0:
            check(data['last_input_tick'] is None and data['actions_applied'] is None, 'initial state has no preceding action')
        else:
            check(data['last_input_tick']==data['state_tick']-1 and data['actions_applied'] is not None, 'telemetry preceding action invalid')
        check(abs(data['simulation_time_s']-data['state_tick']/corpus['scenario']['physics_hz'])<1e-9, 'telemetry time inconsistent with state tick')
        check({x['wheel_id'] for x in data['wheel_states']}=={x['id'] for x in corpus['vehicle']['wheels']}, 'telemetry wheel mapping invalid')
    elif kind == 'asset-manifest':
        ids=[a['id'] for a in data['assets']]
        check(len(ids)==len(set(ids)), 'asset IDs must be unique')
        deps={a['id']:a['dependency_ids'] for a in data['assets']}
        check(all(d in deps for xs in deps.values() for d in xs), 'asset dependency absent')
        active=set();done=set()
        def visit(node):
            if node in active:
                errors.append('asset dependency cycle');return
            if node in done or node not in deps:return
            active.add(node)
            for child in deps[node]:visit(child)
            active.remove(node);done.add(node)
        for node in deps:visit(node)
    elif kind == 'capture':
        check(data['raw_layout']['row_stride_bytes']>=data['width_px']*4, 'RGBA stride is smaller than one pixel row')
        check(data['scenario_id']==corpus['scenario']['id'], 'capture scenario absent')
        check(data['state_tick']<=corpus['scenario']['duration_ticks'], 'capture state outside scenario')
        check(data['vertical_fov_rad']<math.pi, 'vertical FOV must be below pi')
    return errors


def check_schemas() -> None:
    try:
        from jsonschema import Draft202012Validator
        from referencing import Registry, Resource
    except ImportError:
        problem('schema validation requires tools/docs/requirements.txt; schemas not checked')
        return
    schemas={}
    for path in sorted((ROOT/'schemas').glob('*.schema.json')):
        try:
            document=read_json(path)
            Draft202012Validator.check_schema(document)
            schemas[path.name]=document
        except Exception as error:
            problem(f'{path.name}: invalid schema: {error}')
    if ERRORS:
        return
    registry=Registry().with_resources((doc['$id'],Resource.from_contents(doc)) for doc in schemas.values())
    validators={name.removesuffix('.schema.json'):Draft202012Validator(doc,registry=registry) for name,doc in schemas.items()}
    corpus={p.name.removesuffix('.example.json'):read_json(p) for p in sorted((ROOT/'examples').glob('*.example.json'))}

    def validate(kind: str, data: dict) -> list[str]:
        structural=[f'{e.json_path}: {e.message}' for e in validators[kind].iter_errors(data)]
        return structural if structural else semantic_errors(kind,data,corpus)

    for kind,data in corpus.items():
        if data.get('$schema')!='../schemas/'+kind+'.schema.json':
            problem(f'{kind}: incorrect local schema reference')
        for error in validate(kind,data):
            problem(f'{kind}.example.json: {error}')
    # Mutations that must be rejected: real contract failures, not an imitation of the runtime.
    cases=[]
    def mutated(kind,label,change):
        data=copy.deepcopy(corpus[kind]);change(data);cases.append((kind,label,data))
    mutated('vehicle','negative mass',lambda d:d['body'].__setitem__('mass_kg',-1))
    mutated('vehicle','duplicate wheel ID',lambda d:d['wheels'][1].__setitem__('id',d['wheels'][0]['id']))
    mutated('vehicle','unsorted torque curve',lambda d:d['engine']['torque_curve'][1].__setitem__('rpm',800))
    mutated('map','zero quaternion',lambda d:d['spawns'][0]['pose'].__setitem__('orientation_xyzw',[0,0,0,0]))
    mutated('scenario','missing initial input',lambda d:d['input_keyframes'][0].__setitem__('tick',1))
    mutated('scenario','steering out of range',lambda d:d['input_keyframes'][0]['actions'].__setitem__('steering',2))
    mutated('scenario','unknown field',lambda d:d.__setitem__('duraton_ticks',5))
    mutated('settings','unknown schema version',lambda d:d.__setitem__('schema_version',2))
    mutated('replay','missing tick',lambda d:d['frames'].pop(1))
    mutated('capture','invalid row stride',lambda d:d['raw_layout'].__setitem__('row_stride_bytes',4))
    mutated('asset-manifest','path traversal',lambda d:d['assets'][0].__setitem__('cooked_path','../escape.glb'))
    mutated('asset-manifest','missing dependency',lambda d:d['assets'][0]['dependency_ids'].append('missing.asset'))
    mutated('capture','complete capture without hashes',lambda d:d.__setitem__('capture_status','complete'))
    mutated('telemetry','input tick before initial state',lambda d:d.__setitem__('last_input_tick',0))
    for kind,label,data in cases:
        if not validate(kind,data):
            problem(f'negative check accepted invalid data: {label}')
    COUNTS['schemas_checked']=len(schemas)
    COUNTS['valid_examples_checked']=len(corpus)
    COUNTS['invalid_mutations_rejected']=len(cases)-sum('negative check accepted' in e for e in ERRORS)


def main() -> int:
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--schemas',action='store_true',help='also validate schemas, examples and negative contract checks')
    args=parser.parse_args()
    check_markdown()
    check_json_and_registry()
    if args.schemas and not ERRORS:
        check_schemas()
    print(json.dumps({'status':'failed' if ERRORS else 'passed','scope':'documentation_only','schemas_requested':args.schemas,'checks':COUNTS,'errors':ERRORS,'limits':['Does not build or execute the game.','Does not fetch external links or validate heading fragments.','Does not verify asset bytes, physical behavior or graphics.','Candidate dependency commits are syntax-checked, not built.']},ensure_ascii=False,indent=2))
    return 1 if ERRORS else 0


if __name__=='__main__':
    raise SystemExit(main())
