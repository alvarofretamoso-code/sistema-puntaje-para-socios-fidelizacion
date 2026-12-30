from decimal import Decimal
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0002_transacciones_nombre_campania'),
    ]

    operations = [
        migrations.AlterField(
            model_name='socios',
            name='dni_socio',
            field=models.IntegerField(),
        ),
        migrations.AlterField(
            model_name='socios',
            name='email_socio',
            field=models.CharField(max_length=100),
        ),
        migrations.AlterField(
            model_name='transacciones',
            name='puntos_sumados',
            field=models.DecimalField(decimal_places=2, default=Decimal('0'), max_digits=10),
        ),
        migrations.AlterField(
            model_name='canjes',
            name='puntos_canjeados',
            field=models.DecimalField(decimal_places=2, default=Decimal('0'), max_digits=10),
        ),
        migrations.AddConstraint(
            model_name='socios',
            constraint=models.UniqueConstraint(fields=('id_cliente', 'dni_socio'), name='unique_socio_dni_por_cliente'),
        ),
        migrations.AddConstraint(
            model_name='socios',
            constraint=models.UniqueConstraint(fields=('id_cliente', 'email_socio'), name='unique_socio_email_por_cliente'),
        ),
    ]
