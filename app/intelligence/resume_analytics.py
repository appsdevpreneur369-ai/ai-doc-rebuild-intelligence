from datetime import datetime


class ResumeAnalytics:

    # -------------------------------------
    # TOTAL EXPERIENCE (Overlap Safe)
    # -------------------------------------
    @staticmethod
    def calculate_total_experience(entries):

        periods = []

        for e in entries:
            start = e.get("start_date")
            end = e.get("end_date")

            if not start:
                continue

            start_dt = datetime.strptime(start, "%Y-%m")

            if end == "Present":
                end_dt = datetime.today()
            else:
                end_dt = datetime.strptime(end, "%Y-%m")

            periods.append((start_dt, end_dt))

        periods.sort(key=lambda x: x[0])

        merged = []

        for start, end in periods:
            if not merged:
                merged.append([start, end])
            else:
                last_start, last_end = merged[-1]

                if start <= last_end:
                    merged[-1][1] = max(last_end, end)
                else:
                    merged.append([start, end])

        total_months = 0

        for start, end in merged:
            total_months += (end.year - start.year) * 12 + (end.month - start.month)

        return total_months

    # -------------------------------------
    # GAP DETECTION
    # -------------------------------------
    @staticmethod
    def calculate_gaps(entries):

        gaps = []

        sorted_entries = sorted(
            entries,
            key=lambda x: x["start_date"] or ""
        )

        for i in range(1, len(sorted_entries)):

            prev_end = sorted_entries[i - 1]["end_date"]
            current_start = sorted_entries[i]["start_date"]

            if not prev_end or prev_end == "Present":
                continue

            prev_end_dt = datetime.strptime(prev_end, "%Y-%m")
            current_start_dt = datetime.strptime(current_start, "%Y-%m")

            gap_months = (
                (current_start_dt.year - prev_end_dt.year) * 12 +
                (current_start_dt.month - prev_end_dt.month)
            )

            if gap_months > 1:
                gaps.append({
                    "gap_after_company": sorted_entries[i - 1]["company"],
                    "gap_months": gap_months
                })

        return gaps

    # -------------------------------------
    # STABILITY METRICS
    # -------------------------------------
    @staticmethod
    def stability_metrics(entries):

        if not entries:
            return {}

        durations = [e.get("duration_months", 0) for e in entries]

        longest = max(durations) if durations else 0
        avg = sum(durations) / len(durations) if durations else 0

        most_recent = entries[0]["company"] if entries else None

        return {
            "longest_tenure_months": longest,
            "average_tenure_months": round(avg, 2),
            "most_recent_company": most_recent
        }

    # -------------------------------------
    # EXECUTIVE SUMMARY
    # -------------------------------------
    @staticmethod
    def generate_career_summary(entries, analytics):

        total_years = analytics.get("total_years", 0)
        stability = analytics.get("stability_metrics", {})
        gaps = analytics.get("gaps_detected", [])

        most_recent = stability.get("most_recent_company")
        longest = stability.get("longest_tenure_months", 0)

        summary = []

        summary.append(
            f"Professional with {round(total_years)}+ years of experience."
        )

        if most_recent:
            summary.append(
                f"Most recently associated with {most_recent}."
            )

        if longest:
            summary.append(
                f"Longest tenure: {round(longest / 12, 1)} years."
            )

        if gaps:
            summary.append(
                f"{len(gaps)} career gap(s) detected."
            )
        else:
            summary.append(
                "No major career gaps detected."
            )

        return " ".join(summary)