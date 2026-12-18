def format_report_as_markdown(data: dict) -> str:
    lines = ["# Competitive Analysis Report\n"]

    def render(value, heading_level=2):
        if isinstance(value, dict):
            for key, item in value.items():
                title = key.replace("_", " ").title()
                if isinstance(item, (dict, list)):
                    lines.append(f"\n{'#' * min(heading_level, 6)} {title}\n")
                    render(item, heading_level + 1)
                else:
                    lines.append(f"**{title}:** {item}\n")

        elif isinstance(value, list):
            for item in value:
                if isinstance(item, dict):
                    lines.append("\n---\n")
                    render(item, heading_level)
                else:
                    lines.append(f"- {item}\n")

        else:
            lines.append(f"{value}\n")

    render(data)

    return "\n".join(lines)
