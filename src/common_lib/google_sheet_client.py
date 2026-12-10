import pandas as pd
from gspread import Client, service_account_from_dict

from config import environment_configuration


class GoogleSheetClient:
    def __init__(self, json_data: dict, table_id: str):
        self._table_client: Client = service_account_from_dict(json_data)
        self._table = self._table_client.open_by_key(table_id)

    def get_data_from_table(
        self, sheet_name: str, header_border: int | None = None
    ) -> dict:
        """
        Получить данные с листа
        :param sheet_name: Название листа
        :param header_border: Граница таблицы
        :return: Dict - Данные листа
        """

        worksheet = self._table.worksheet(sheet_name)
        raw_data = worksheet.get_all_values()

        data = {}

        for index, row in enumerate(raw_data):
            row = row[:header_border]
            if index == 0:
                data = {key: [] for key in row}
                continue

            for key, value in zip(data.keys(), row):
                data[key].append(value)

        return data

    def get_data_from_table_as_dataframe(
        self, sheet_name: str, header_border: int | None = None
    ) -> pd.DataFrame:
        """
        Получить данные с листа в виде датафрейма
        :param sheet_name: Название листа
        :param header_border: Граница таблицы
        :return: pd.DataFrame - Данные листа
        """

        result = self.get_data_from_table(
            sheet_name=sheet_name, header_border=header_border
        )

        try:
            data_df = pd.DataFrame(result)
        except Exception as e:  # noqa: BLE001
            print(f"Ошибка преобразования к датафрейму {e}")
            data_df = pd.DataFrame()

        return data_df

    def get_users(self) -> pd.DataFrame:
        """
        Получить всех пользователей с таблицы
        :return: pd.DataFrame - Датафрейм с пользователями
        """

        return self.get_data_from_table_as_dataframe(
            sheet_name="Работает ФСБ", header_border=8
        )

    @property
    def client(self) -> Client:
        return self.client

    @property
    def worksheets(self):
        return self.client.worksheets() # type: ignore


swift_table_client = GoogleSheetClient(
    json_data=environment_configuration.google_sheet_json,
    table_id=environment_configuration.sheet_id,
)
