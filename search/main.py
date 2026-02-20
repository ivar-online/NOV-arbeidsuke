import csv
from io import StringIO
import logging
from collections import Counter

logging.basicConfig(level=logging.INFO)

def load_data(file_obj, target_column, category):
    try:
        _file = file_obj.read().decode('utf-8')
        file_like_object = StringIO(_file)

        delimiter = detect_delimiter(file_like_object)

        # Convert + normalize to comma-separated CSV and pad rows consistently
        new_csv = convert_to_csv(file_like_object, delimiter)

        # IMPORTANT: find header/index BEFORE you create the reader you will iterate
        target_column_index, header = find_index_in_header(new_csv, target_column)

        # Now iterate data rows (skip header)
        new_csv.seek(0)
        reader = csv.reader(new_csv)
        next(reader, None)  # skip header row

        try:
            antall_dict, matching_rows = antall(reader, category, target_column_index)
        except IndexError:
            return {
                "message": "This error occurs because of the file. Please provide a CSV-like file or an actual .csv file with the correct number of columns."
            }

        if category not in antall_dict:
            example_content = list(antall_dict.keys())[:10]
            return {
                "message": "Content not found. Make sure to type the content exactly like in the file (including uppercase letters).",
                "content": f"Here are some examples of content in '{header[target_column_index]}' column:",
                "example_content": example_content
            }

        return {
            "message": f"Found {antall_dict[category]} row(s) with column '{header[target_column_index]}', and content '{category}'",
            "matching_rows": matching_rows,
            "header": header
        }

    except Exception as e:
        logging.error(f"Error processing file: {e}")
        return {"message": str(e)}


def antall(reader, category, index):
    matching_rows = []
    antall_dict = {}
    new_category = category.strip()

    for row in reader:
        cell_value = row[index]  # safe because rows are padded
        if cell_value == new_category:
            matching_rows.append(row)
        antall_dict[cell_value] = antall_dict.get(cell_value, 0) + 1

    return antall_dict, matching_rows


def detect_delimiter(file_like):
    sample_lines = [file_like.readline() for _ in range(10)]
    file_like.seek(0)

    delimiters = [',', '\t', ';', '|', ':']
    delimiter_counts = Counter()

    for line in sample_lines:
        for delim in delimiters:
            delimiter_counts[delim] += line.count(delim)

    most_likely_delimiter, count = delimiter_counts.most_common(1)[0]
    if most_likely_delimiter in delimiters and count > 0:
        return most_likely_delimiter
    raise ValueError("Could not detect a suitable delimiter. Ensure the file has a consistent format.")


def find_index_in_header(file_like, target_column):
    file_like.seek(0)
    reader = csv.reader(file_like)
    header = next(reader)

    target_column_lower = target_column.strip().lower()
    header_lower = [col.lower() for col in header]

    if target_column_lower in header_lower:
        return header_lower.index(target_column_lower), header

    raise ValueError(f"'{target_column}' not found in header. Header: {header}")


def convert_to_csv(input_data, delimiter):
    """
    Normalizes an input delimited file to comma-separated CSV in a StringIO,
    and pads every row to a consistent column count.

    Strategy:
    - Use the header length as the target column count.
    - Fallback to max row length if header is empty/missing.
    """
    input_data.seek(0)
    reader = csv.reader(input_data, delimiter=delimiter)

    rows = list(reader)
    if not rows:
        return StringIO("")  # empty file

    header = rows[0]
    header_len = len(header)

    # Fallback if header seems missing/empty
    max_len = max(len(r) for r in rows)
    target_cols = header_len if header_len > 0 else max_len

    output_data = StringIO()
    writer = csv.writer(output_data, quotechar='"', quoting=csv.QUOTE_ALL)

    for row in rows:
        if len(row) < target_cols:
            row = row + [""] * (target_cols - len(row))
        writer.writerow(row)

    output_data.seek(0)
    return output_data


def one_key(file_obj, *keys):
    try:
        _file = file_obj.read().decode('utf-8')
        file_like_object = StringIO(_file)

        delimiter = detect_delimiter(file_like_object)
        new_csv = convert_to_csv(file_like_object, delimiter)

        reader = csv.reader(new_csv)
        header = next(reader, [])

        if len(keys) == 1:
            matching_rows = find_matching_keys1(reader, keys[0])
            return {
                "message": f"Found {len(matching_rows)} row(s) with '{keys[0]}'",
                "matching_rows": matching_rows,
                "header": header
            }

        matching_rows = find_matching_keys_multiple(reader, keys)
        return {
            "message": f"Found {len(matching_rows)} row(s) with keys {', '.join(keys)}",
            "matching_rows": matching_rows,
            "header": header
        }

    except Exception as e:
        logging.error(f"Error processing file: {e}")
        return {"message": str(e)}


def find_matching_keys1(reader, key1):
    matching_rows = []
    for row in reader:
        if key1 == "":
            if any(el == "" for el in row):
                matching_rows.append(row)
        else:
            if any(key1 in el for el in row):
                matching_rows.append(row)
    return matching_rows


def find_matching_keys_multiple(reader, keys):
    matching_rows = []
    for row in reader:
        if all(any(el == "" if key == "" else key in el for el in row) for key in keys):
            matching_rows.append(row)
    return matching_rows