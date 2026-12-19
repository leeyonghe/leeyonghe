# leeblog-web 컨테이너 안에서 `python manage.py shell` 로 실행된다.
# 발행된 글 목록을 README 용 Markdown 으로 만들어 BEGIN/END 표시 사이에 출력한다.
from urllib.parse import quote

from django.db.models import Count, Max, Q
from django.utils import timezone

from blog.models import Category, Post

SITE = "https://leeblog.store"
pub = Q(posts__published=True)


def esc(s):
    return s.replace("|", "\\|").replace("[", "\\[").replace("]", "\\]")


def day(dt):
    return timezone.localtime(dt).strftime("%Y-%m-%d")


posts = Post.objects.filter(published=True)
lines = [
    f"총 **{posts.count()}편**의 글이 **{Category.objects.filter(pub).distinct().count()}개 시리즈**로 연재되어 있습니다.  ",
    f"A total of **{posts.count()} posts** across **{Category.objects.filter(pub).distinct().count()} series**.",
    "",
    "#### 최근 글 (Latest Posts)",
    "",
]
for p in posts.select_related("category").order_by("-created_at")[:5]:
    lines.append(f"- {day(p.created_at)} · [{esc(p.title)}]({SITE}{p.get_absolute_url()})")

lines += ["", "#### 시리즈 (Series)", "", "| 시리즈 (Series) | 글 수 (Posts) | 최근 글 (Latest) |", "| --- | :---: | --- |"]
cats = (Category.objects.annotate(n=Count("posts", filter=pub), last=Max("posts__created_at", filter=pub))
        .filter(n__gt=0).order_by("-last"))
for c in cats:
    latest = c.posts.filter(published=True).order_by("-created_at").first()
    url = f"{SITE}/category/{quote(c.slug)}/"
    lines.append(f"| [{esc(c.name)}]({url}) | {c.n} | [{esc(latest.title)}]({SITE}{latest.get_absolute_url()}) ({day(latest.created_at)}) |")

print("@@BEGIN@@")
print("\n".join(lines))
print("@@END@@")
