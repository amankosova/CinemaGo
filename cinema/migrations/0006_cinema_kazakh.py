from django.db import migrations, models

ADDRESSES = {'Halyk IMAX Aport Cinema East': 'Құлжа тас жолы, 106, Aport East сауда орталығы, 2-қабат', 'Kinoforum 15 (ТРЦ Forum)': 'Сейфуллин көшесі, 617, Forum Almaty сауда орталығы, 5-қабат', 'Cinemax Dostyk Multiplex': 'Самал-2 шағынауданы, 111, Dostyk Plaza сауда орталығы', 'Lumiera Cinema (ЦУМ)': 'Абылай хан даңғылы, 62, Арбат'}


def fill_kazakh(apps, schema_editor):
    Cinema = apps.get_model("cinema", "Cinema")
    cinemas = Cinema.objects.using(schema_editor.connection.alias)
    for name, address in ADDRESSES.items():
        cinemas.filter(name=name, address_kk="").update(address_kk=address)
    cinemas.filter(city_ru="Алматы", city_kk="").update(city_kk="Алматы")


class Migration(migrations.Migration):
    dependencies = [("cinema", "0005_movie_trailer_url")]
    operations = [
        migrations.AddField(model_name="cinema", name="city_kk", field=models.CharField("City (Kazakh)", max_length=60, blank=True, default="")),
        migrations.AddField(model_name="cinema", name="address_kk", field=models.CharField("Address (Kazakh)", max_length=200, blank=True, default="")),
        migrations.RunPython(fill_kazakh, migrations.RunPython.noop),
    ]
