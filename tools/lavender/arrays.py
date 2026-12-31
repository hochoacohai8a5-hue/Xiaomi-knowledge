import sys
import zipfile

from loguru import logger

logger.remove()
from androguard.core.axml import ARSCParser

a = ARSCParser(zipfile.ZipFile(sys.argv[1]).read("resources.arsc"))
print(a.get_packages_names())
a._analyse()
for n in [
    "high_device_cpu_list",
    "middle_device_cpu_list",
    "low_device_cpu_list",
    "high_device_gpu_list",
    "middle_device_gpu_list",
    "low_device_gpu_list",
    "white_list_device",
    "white_list_device_level",
]:
    i = a.get_res_id_by_key("android.miui", "array", n)
    print(n, hex(i) if i else None)
    if not i:
        continue
    for cfg, item in a.get_res_configs(i):
        print(
            cfg.get_qualifier(),
            [
                (
                    a.stringpool_main.getString(v.data)
                    if v.data_type == 3
                    else v.format_value()
                )
                for k, v in item.item.items
            ],
        )
