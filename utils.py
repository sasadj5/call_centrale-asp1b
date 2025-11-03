import re
from datetime import datetime


def normalize_phone(phone_number):

    if not phone_number:
        return ""
    return re.sub(r'[^\d]', '', phone_number)


def parse_duration(duration_str):

    try:
        parts = duration_str.split(':')
        if len(parts) == 3:
            hours, minutes, seconds = map(int, parts)
            return hours * 3600 + minutes * 60 + seconds
        elif len(parts) == 2:
            minutes, seconds = map(int, parts)
            return minutes * 60 + seconds
        else:
            return int(parts[0])
    except (ValueError, IndexError):
        return 0


def format_duration(seconds):

    hours = seconds // 3600
    minutes = (seconds % 3600) // 60
    secs = seconds % 60
    return f"{hours:02d}:{minutes:02d}:{secs:02d}"


def parse_datetime(datetime_str):

    try:
        return datetime.strptime(datetime_str, '%d.%m.%Y %H:%M:%S')
    except ValueError:
        return None


def validate_phone(phone_number):

    normalized = normalize_phone(phone_number)
    return normalized.isdigit() and len(normalized) > 0


def load_phones_from_file(filename):

    phones = {}
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            next(f)  # Preskačemo header
            for line in f:
                line = line.strip()
                if ',' in line:
                    parts = line.split(',', 1)
                    if len(parts) == 2:
                        name = parts[0].strip()
                        phone = normalize_phone(parts[1].strip())
                        if validate_phone(phone):
                            phones[phone] = name
    except FileNotFoundError:
        print(f"Fajl {filename} nije pronađen!")
    return phones


def load_calls_from_file(filename):

    calls = []
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            batch = []
            batch_size = 10000
            
            for line in f:
                batch.append(line)
                if len(batch) >= batch_size:
                    calls.extend(process_calls_batch(batch))
                    batch = []
            
            # Obrađuj ostatak
            if batch:
                calls.extend(process_calls_batch(batch))
                
    except FileNotFoundError:
        print(f"Fajl {filename} nije pronađen!")
    return calls


def process_calls_batch(batch):

    processed = []
    for line in batch:
        line = line.strip()
        if line and ',' in line:
            parts = [part.strip() for part in line.split(',')]
            if len(parts) >= 4:
                caller = normalize_phone(parts[0])
                callee = normalize_phone(parts[1])
                date_time = parts[2]
                duration = parts[3]
                
                if validate_phone(caller) and validate_phone(callee):
                    processed.append({
                        'caller': caller,
                        'callee': callee,
                        'datetime': date_time,
                        'duration': duration
                    })
    return processed


def load_blocked_numbers(filename):

    blocked = set()
    try:
        with open(filename, 'r', encoding='utf-8') as f:
            for line in f:
                phone = normalize_phone(line.strip())
                if validate_phone(phone):
                    blocked.add(phone)
    except FileNotFoundError:
        print(f"Fajl {filename} nije pronađen!")
    return blocked


def split_name(full_name):

    parts = full_name.strip().split()
    if len(parts) >= 2:
        first_name = parts[0]
        last_name = ' '.join(parts[1:])
        return first_name, last_name
    elif len(parts) == 1:
        return parts[0], ""
    else:
        return "", ""
