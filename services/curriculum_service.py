from data.curriculum import CURRICULUM

def get_all_lessons():
    lessons = []
    for module_idx, module in enumerate(CURRICULUM):
        for lesson in module["lessons"]:
            lesson["module_title"] = module["title"]
            lesson["module_index"] = module_idx
            lessons.append(lesson)
    return lessons

ALL_LESSONS = get_all_lessons()

def get_lesson_by_index(index: int):
    if 0 <= index < len(ALL_LESSONS):
        return ALL_LESSONS[index]
    return None

def get_total_lessons():
    return len(ALL_LESSONS)

def get_module_for_lesson_index(lesson_index: int) -> int | None:
    """Get module index for a given lesson index."""
    if 0 <= lesson_index < len(ALL_LESSONS):
        return ALL_LESSONS[lesson_index]["module_index"]
    return None

def get_total_modules():
    return len(CURRICULUM)

def get_module_info(module_index: int):
    """Get module title and description."""
    if 0 <= module_index < len(CURRICULUM):
        return CURRICULUM[module_index]
    return None
