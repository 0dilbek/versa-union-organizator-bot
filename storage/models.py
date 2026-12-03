from tortoise import fields, models

class User(models.Model):
    id = fields.IntField(pk=True)
    tg_id = fields.BigIntField(unique=True)
    full_name = fields.CharField(max_length=255, null=True)
    username = fields.CharField(max_length=255, null=True)
    created_at = fields.DatetimeField(auto_now_add=True)

    class Meta:
        table = "users"

class Form(models.Model):
    id = fields.IntField(pk=True)
    user = fields.ForeignKeyField("models.User", related_name="forms")
    status = fields.CharField(max_length=50, default="pending")
    level = fields.CharField(max_length=50, null=True)  # owner/admin
    chat_id = fields.BigIntField()
    chat_title = fields.CharField(max_length=255, null=True)
    chat_invite_link = fields.CharField(max_length=255, null=True)
    created_at = fields.DatetimeField(auto_now_add=True)

    class Meta:
        table = "forms"
        unique_together = (("user", "chat_id"),)
