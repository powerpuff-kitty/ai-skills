def _format_row(item, missing_owner):
    return {
        'id': item['id'],
        'label': item['label'].strip(),
        'priority': item['priority'],
        'owner': item['owner'] if item['owner'] is not None else missing_owner,
    }


def active_rows(items):
    rows = []
    for item in items:
        if item['archived']:
            continue
        rows.append(_format_row(item, 'Unassigned'))
    return sorted(rows, key=lambda row: -row['priority'])


def archived_rows(items):
    rows = []
    for item in items:
        if not item['archived']:
            continue
        rows.append(_format_row(item, 'Former member'))
    return sorted(rows, key=lambda row: -row['priority'])
