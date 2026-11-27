from pydantic import Field, AliasPath, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing import Optional, Dict, List
from aiogram.types.chat_permissions import ChatPermissions

ACCESS_USER_PERMISSIONS = ChatPermissions(
    can_send_messages=True,
    can_send_media_messages=True,
    can_send_other_messages=True,
    can_send_audios=True,
    can_send_photos=True,
    can_send_videos=True,
    can_send_documents=True,
    can_send_polls=True,
    can_set_channels=True,
    can_send_video_notes=True,
    can_send_voice_notes=True,
)

NOT_ACCESS_USER_PERMISSIONS  = ChatPermissions(
    can_send_messages=False,
    can_send_media_messages=False,
    can_send_other_messages=False,
    can_send_audios=False,
    can_send_photos=False,
    can_send_videos=False,
    can_send_documents=False,
    can_send_polls=False,
    can_set_channels=False,
    can_send_video_notes=False,
    can_send_voice_notes=False,
)

class Config(BaseSettings):
    model_config = SettingsConfigDict(
        env_file='.env',
        env_file_encoding='utf-8'
    )

    db_user: str = Field(alias='DB_USER')
    db_pass: str = Field(alias='DB_PASS')
    db_host: str = Field(alias='DB_HOST')
    db_port: str = Field(alias='DB_PORT')
    db_name: str = Field(alias='DB_NAME')

    tg_trade_group_id: int = Field(alias='TG_TRADE_GROUP_ID')
    tg_main_group_id: int = Field(alias='TG_GROUP_ID')

    bot_token: str = Field(alias='BOT_TOKEN')

    sheet_id: str = Field(alias='SHEET_ID')
    google_sheet_json: Dict = Field(alias='GOOGLE_SHEET_JSON_DATA')

    ignore_users: List[str] = Field(alias='IGNORE_USERS')

    tg_api_id: int = Field(alias='TG_API_ID')
    tg_api_hash: str = Field(alias='TG_API_HASH')


environment_configuration = Config()

WELCOME_MESSAGE = ("Приветствую @{invited_username} в нашем уютном клубе!"
                   "\n\nУ нас есть правило: Каждый новоприбывший должен заполнить таблицу https://docs.google.com/spreadsheets/d/1jStirZh3ve0CtwyH6GCBpwfXwhlMTmyUBGzFBOikXHY/edit?gid=0&clckid=57df63e4#gid=0."
                   "\n\nНа данный момент у тебя ограничена возможность писать, она появится только когда ты заполнишь таблицу и нажмешь кнопку 'Проверить'"
                   "\nЕсли возникли сложности, то пиши @Danila877")