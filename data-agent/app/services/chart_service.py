import re

from typing import Any



import pandas as pd



DATE_PATTERNS = [

    re.compile(r"^\d{4}-\d{2}-\d{2}"),

    re.compile(r"^\d{4}/\d{2}/\d{2}"),

    re.compile(r"^\d{4}年"),

]





class ChartService:

    def infer_chart(self, columns: list[str], rows: list[dict]) -> dict[str, Any]:

        if not rows or not columns:

            return self._not_chartable("没有可展示的数据")



        if len(columns) < 2:

            return self._not_chartable("至少需要两列数据才能生成图表")



        dataframe = pd.DataFrame(rows, columns=columns)

        column_types = {column: self._infer_column_type(dataframe[column]) for column in columns}



        numeric_columns = [column for column in columns if column_types[column] == "numeric"]

        date_columns = [column for column in columns if column_types[column] == "date"]

        category_columns = [column for column in columns if column_types[column] == "category"]



        if not numeric_columns:

            return self._not_chartable("未检测到数值列，无法生成图表")



        if date_columns:

            x_column = date_columns[0]

            chart_type = "line"

        elif category_columns:

            x_column = category_columns[0]

            chart_type = "bar"

        else:

            x_column = columns[0]

            numeric_columns = [column for column in numeric_columns if column != x_column]

            if not numeric_columns:

                return self._not_chartable("未检测到可用的维度列")

            chart_type = "line" if len(dataframe) > 10 else "bar"



        x_data = [self._format_axis_label(value) for value in dataframe[x_column].tolist()]

        series = []

        for numeric_column in numeric_columns:

            y_data = [self._to_float(value) for value in dataframe[numeric_column].tolist()]

            series.append(

                {

                    "name": numeric_column,

                    "type": chart_type,

                    "data": y_data,

                }

            )



        option = {

            "color": ["#409eff", "#67c23a", "#e6a23c", "#f56c6c", "#909399"],

            "tooltip": {"trigger": "axis"},

            "grid": {"left": "3%", "right": "4%", "bottom": "3%", "containLabel": True},

            "xAxis": {

                "type": "category",

                "data": x_data,

                "axisLabel": {"rotate": 30 if len(x_data) > 6 else 0},

            },

            "yAxis": {"type": "value"},

            "series": series,

        }

        if len(series) > 1:

            option["legend"] = {"data": [item["name"] for item in series]}



        return {

            "chartable": True,

            "chart_type": chart_type,

            "reason": None,

            "option": option,

        }



    def _not_chartable(self, reason: str) -> dict[str, Any]:

        return {

            "chartable": False,

            "chart_type": None,

            "reason": reason,

            "option": None,

        }



    def _infer_column_type(self, series: pd.Series) -> str:

        non_null = series.dropna()

        if non_null.empty:

            return "category"



        numeric_count = 0

        date_count = 0

        for value in non_null.head(50):

            if self._is_numeric(value):

                numeric_count += 1

            elif self._is_date_like(value):

                date_count += 1



        sample_size = min(len(non_null), 50)

        if numeric_count / sample_size >= 0.8:

            return "numeric"

        if date_count / sample_size >= 0.8:

            return "date"

        return "category"



    def _is_numeric(self, value: Any) -> bool:

        if value is None:

            return False

        if isinstance(value, bool):

            return False

        if isinstance(value, (int, float)):

            return True

        try:

            float(str(value).replace(",", ""))

            return True

        except (ValueError, TypeError):

            return False



    def _is_date_like(self, value: Any) -> bool:

        if value is None:

            return False

        text = str(value).strip()

        if not text:

            return False

        for pattern in DATE_PATTERNS:

            if pattern.match(text):

                return True

        try:

            pd.to_datetime(text)

            return True

        except (ValueError, TypeError):

            return False



    def _to_float(self, value: Any) -> float:

        if value is None:

            return 0.0

        if isinstance(value, (int, float)):

            return float(value)

        try:

            return float(str(value).replace(",", ""))

        except (ValueError, TypeError):

            return 0.0



    def _format_axis_label(self, value: Any) -> str:

        if value is None:

            return ""

        if hasattr(value, "strftime"):

            return value.strftime("%Y-%m-%d")

        return str(value)

