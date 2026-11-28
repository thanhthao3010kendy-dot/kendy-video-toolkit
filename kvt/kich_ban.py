"""Read the explicit first-stage project configuration."""


def configure(project):
    script = project.get("kich_ban")
    voice = project.get("loi_doc")
    if script is None and voice is None:
        return False
    if not isinstance(script, dict) or script.get("che_do") != "co_san":
        raise ValueError("Gói đầu hỗ trợ kich_ban.che_do=co_san.")
    if not isinstance(script.get("tep"), str) or not script["tep"]:
        raise ValueError("Thiếu kich_ban.tep.")
    if voice is not None and (not isinstance(voice, dict) or voice.get("che_do") != "giu_tieng_goc"):
        raise ValueError("Gói đầu hỗ trợ loi_doc.che_do=giu_tieng_goc.")
    if project.get("long_tieng") or project.get("am_thanh_rieng") or project.get("canh"):
        raise ValueError("Luồng giữ tiếng gốc yêu cầu một video và không dùng tệp tiếng thay thế.")
    project["loi_goc"] = script["tep"]
    return True
