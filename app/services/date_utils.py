from datetime import datetime


class DateUtils:

    @staticmethod
    def normalize_date(date_str):

        if not date_str:
            return None

        date_str = date_str.strip()

        if date_str.lower() in ["till date", "tilldate", "present"]:
            return "Present"

        try:
            dt = datetime.strptime(date_str, "%m/%Y")
            return dt.strftime("%Y-%m")
        except:
            return None

    @staticmethod
    def months_between(start, end):

        if not start:
            return 0

        start_dt = datetime.strptime(start, "%Y-%m")

        if end == "Present":
            end_dt = datetime.today()
        else:
            end_dt = datetime.strptime(end, "%Y-%m")

        return (end_dt.year - start_dt.year) * 12 + (end_dt.month - start_dt.month)