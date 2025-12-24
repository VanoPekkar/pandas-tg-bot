from data.curriculum import CURRICULUM

def get_all_lessons():
    lessons = []
    for module in CURRICULUM:
        for lesson in module["lessons"]:
            lesson["module_title"] = module["title"]
            lessons.append(lesson)
    return lessons

ALL_LESSONS = get_all_lessons()

def get_lesson_by_index(index: int):
    if 0 <= index < len(ALL_LESSONS):
        return ALL_LESSONS[index]
    return None

def get_total_lessons():
    return len(ALL_LESSONS)
