"""Create simple SVG figures from the benchmark summary using only Python stdlib."""

import csv
import os


COLORS = {"Naive": "#2563eb", "Boyer-Moore": "#ea580c"}


def read_summary(summary_path):
    with open(summary_path, "r", encoding="utf-8", newline="") as csv_file:
        return list(csv.DictReader(csv_file))


def filtered_rows(rows, pattern_length, composition, match_level):
    selected = []

    for row in rows:
        if (
            int(row["pattern_length"]) == pattern_length
            and row["composition"] == composition
            and row["match_level"] == match_level
        ):
            selected.append(row)

    return selected


def make_line_chart(rows, value_key, title, y_label, output_path):
    algorithms = ["Naive", "Boyer-Moore"]
    lengths = sorted(set(int(row["text_length"]) for row in rows))
    width = 900
    height = 520
    left = 105
    right = 45
    top = 85
    bottom = 100
    plot_width = width - left - right
    plot_height = height - top - bottom

    values = []

    for row in rows:
        values.append(float(row[value_key]))

    maximum = max(values) if values else 1.0
    if maximum <= 0:
        maximum = 1.0

    def x_position(index):
        if len(lengths) <= 1:
            return left + plot_width / 2
        return left + index * plot_width / (len(lengths) - 1)

    def y_position(value):
        return top + plot_height - (value / maximum) * plot_height

    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="900" height="520" viewBox="0 0 900 520">',
        '<rect width="900" height="520" fill="#ffffff"/>',
        '<text x="450" y="38" text-anchor="middle" font-size="23" font-family="Arial" font-weight="bold">'
        + title + '</text>',
    ]

    # Horizontal grid lines and labels.
    for step in range(6):
        value = maximum * step / 5
        y = y_position(value)
        svg.append('<line x1="' + str(left) + '" y1="' + str(y) + '" x2="'
                   + str(left + plot_width) + '" y2="' + str(y)
                   + '" stroke="#e5e7eb" stroke-width="1"/>')
        svg.append('<text x="' + str(left - 15) + '" y="' + str(y + 5)
                   + '" text-anchor="end" font-size="13" font-family="Arial" fill="#374151">'
                   + format(value, ".3g") + '</text>')

    svg.append('<line x1="' + str(left) + '" y1="' + str(top + plot_height)
               + '" x2="' + str(left + plot_width) + '" y2="' + str(top + plot_height)
               + '" stroke="#111827" stroke-width="2"/>')
    svg.append('<line x1="' + str(left) + '" y1="' + str(top)
               + '" x2="' + str(left) + '" y2="' + str(top + plot_height)
               + '" stroke="#111827" stroke-width="2"/>')

    for index, length in enumerate(lengths):
        x = x_position(index)
        svg.append('<text x="' + str(x) + '" y="' + str(top + plot_height + 28)
                   + '" text-anchor="middle" font-size="14" font-family="Arial" fill="#374151">'
                   + str(length) + '</text>')

    svg.append('<text x="' + str(left + plot_width / 2) + '" y="485" text-anchor="middle" '
               'font-size="16" font-family="Arial">Text length (DNA bases)</text>')
    svg.append('<text x="25" y="' + str(top + plot_height / 2)
               + '" transform="rotate(-90 25 ' + str(top + plot_height / 2)
               + ')" text-anchor="middle" font-size="16" font-family="Arial">'
               + y_label + '</text>')

    for algorithm in algorithms:
        algorithm_rows = [row for row in rows if row["algorithm"] == algorithm]
        algorithm_rows.sort(key=lambda row: int(row["text_length"]))
        points = []

        for row in algorithm_rows:
            index = lengths.index(int(row["text_length"]))
            value = float(row[value_key])
            points.append((x_position(index), y_position(value)))

        point_text = " ".join(str(x) + "," + str(y) for x, y in points)
        color = COLORS[algorithm]
        svg.append('<polyline points="' + point_text + '" fill="none" stroke="'
                   + color + '" stroke-width="4" stroke-linejoin="round"/>')

        for x, y in points:
            svg.append('<circle cx="' + str(x) + '" cy="' + str(y)
                       + '" r="6" fill="' + color + '"/>')

    legend_y = 75
    for index, algorithm in enumerate(algorithms):
        x = 320 + index * 210
        svg.append('<line x1="' + str(x) + '" y1="' + str(legend_y)
                   + '" x2="' + str(x + 35) + '" y2="' + str(legend_y)
                   + '" stroke="' + COLORS[algorithm] + '" stroke-width="4"/>')
        svg.append('<text x="' + str(x + 45) + '" y="' + str(legend_y + 5)
                   + '" font-size="14" font-family="Arial">' + algorithm + '</text>')

    svg.append('</svg>')

    with open(output_path, "w", encoding="utf-8") as svg_file:
        svg_file.write("\n".join(svg))


def make_time_breakdown(rows, output_path):
    selected = []

    for algorithm in ["Naive", "Boyer-Moore"]:
        matches = [row for row in rows if row["algorithm"] == algorithm]
        if matches:
            selected.append(matches[0])

    width = 900
    height = 520
    left = 110
    top = 90
    plot_height = 310
    bar_width = 120
    gap = 180
    max_total = max(float(row["average_total_seconds"]) for row in selected)
    if max_total <= 0:
        max_total = 1.0

    svg = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="900" height="520" viewBox="0 0 900 520">',
        '<rect width="900" height="520" fill="#ffffff"/>',
        '<text x="450" y="38" text-anchor="middle" font-size="23" font-family="Arial" font-weight="bold">'
        'Preprocessing and query time breakdown</text>',
    ]

    for index, row in enumerate(selected):
        x = left + index * (bar_width + gap)
        prep = float(row["average_preprocessing_seconds"])
        query = float(row["average_query_seconds"])
        prep_height = prep / max_total * plot_height
        query_height = query / max_total * plot_height
        y_query = top + plot_height - query_height
        y_prep = y_query - prep_height

        svg.append('<rect x="' + str(x) + '" y="' + str(y_query) + '" width="'
                   + str(bar_width) + '" height="' + str(query_height)
                   + '" fill="#2563eb"/>')

        if prep_height > 0:
            svg.append('<rect x="' + str(x) + '" y="' + str(y_prep) + '" width="'
                       + str(bar_width) + '" height="' + str(prep_height)
                       + '" fill="#ea580c"/>')

        svg.append('<text x="' + str(x + bar_width / 2) + '" y="'
                   + str(top + plot_height + 30)
                   + '" text-anchor="middle" font-size="16" font-family="Arial">'
                   + row["algorithm"] + '</text>')
        svg.append('<text x="' + str(x + bar_width / 2) + '" y="'
                   + str(top + plot_height - query_height - prep_height - 12)
                   + '" text-anchor="middle" font-size="13" font-family="Arial">'
                   + format(prep + query, ".3g") + ' s</text>')

    svg.append('<rect x="275" y="455" width="18" height="18" fill="#ea580c"/>')
    svg.append('<text x="300" y="470" font-size="14" font-family="Arial">Preprocessing</text>')
    svg.append('<rect x="470" y="455" width="18" height="18" fill="#2563eb"/>')
    svg.append('<text x="495" y="470" font-size="14" font-family="Arial">Query</text>')
    svg.append('<text x="450" y="505" text-anchor="middle" font-size="12" font-family="Arial" fill="#4b5563">'
               'Illustrates why preprocessing and search are reported separately.</text>')
    svg.append('</svg>')

    with open(output_path, "w", encoding="utf-8") as svg_file:
        svg_file.write("\n".join(svg))


def create_all_charts(summary_path, chart_directory):
    os.makedirs(chart_directory, exist_ok=True)
    rows = read_summary(summary_path)

    selected = filtered_rows(rows, 12, "balanced", "low")
    if selected:
        make_line_chart(
            selected,
            "average_query_seconds",
            "Average query time (pattern length 12, balanced DNA, low matches)",
            "Query time (seconds)",
            os.path.join(chart_directory, "query_time_by_text_length.svg"),
        )
        make_line_chart(
            selected,
            "average_character_comparisons",
            "Character comparisons (pattern length 12, balanced DNA, low matches)",
            "Character comparisons",
            os.path.join(chart_directory, "comparisons_by_text_length.svg"),
        )

    long_case = [
        row for row in rows
        if int(row["text_length"]) == max(int(item["text_length"]) for item in rows)
        and int(row["pattern_length"]) == 12
        and row["composition"] == "balanced"
        and row["match_level"] == "high"
    ]

    if long_case:
        make_time_breakdown(
            long_case,
            os.path.join(chart_directory, "preprocessing_query_breakdown.svg"),
        )
