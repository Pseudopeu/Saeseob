
#!/usr/bin/env python3
"""
Satsapp (Saeseob) - Minimal prototype chat-based web app.
Run: python akdçsldççdjsçs.py
Dependencies: Flask (pip install flask)

This single-file prototype provides:
- Phone-number based signup/login (no SMS, simple verification code simulation)
- One-to-one chats and simple group chats
- Message storage with SQLite
- A simple "feed" (Instagram-like), "reels" (video posts), "explore" (Facebook-like) and a search box that opens Brave search
- Embedded YouTube player in posts

This is a lightweight, runnable prototype for local testing and demonstration only.
"""
from flask import Flask, g, render_template_string, request, redirect, url_for, session, make_response
import sqlite3
import os
import time
import random
from datetime import timedelta
from werkzeug.security import generate_password_hash, check_password_hash

DB = os.path.join(os.path.dirname(__file__), 'satapp.db')

app = Flask(__name__)
app.secret_key = os.urandom(24)
app.permanent_session_lifetime = timedelta(days=30)

LANGUAGES = {
    'pt': 'Português',
    'en': 'English',
    'kr': '한국어',
    'zh': '中文',
    'ja': '日本語'
}

TEXTS = {
    'pt': {
        'title': 'Satsapp / Saeseob',
        'nav_home': 'Início',
        'nav_feed': 'Feed',
        'nav_reels': 'Reels',
        'nav_sites': 'Sites',
        'nav_search': 'Busca',
        'nav_logout': 'Sair',
        'chats_title': 'Contatos / Chats',
        'new_chat': '+ Novo Chat',
        'no_chats': 'Nenhum chat ainda. Crie um novo e adicione amigos.',
        'welcome_user': 'Bem-vindo,',
        'welcome_subtitle': 'Compartilhe posts, assista reels e converse com sua rede em uma interface moderna.',
        'share_posts': 'O que você quer compartilhar?',
        'create_account': 'Criar conta com Gmail',
        'login_account': 'Entrar com Gmail',
        'gmail_prompt': 'Seu Gmail',
        'name_prompt': 'Seu nome',
        'password_prompt': 'Senha forte',
        'image_video_prompt': 'URL de imagem ou vídeo (opcional)',
        'post_button': 'Postar 🐾',
        'create_button': 'Criar conta 🐱',
        'login_button': 'Entrar',
        'remember_cookies': 'Usamos cokyys para lembrar sua sessão com segurança por até 30 dias.',
        'discover': 'Descubra',
        'useful_sites': 'Sites úteis',
        'explore_more': 'Explore mais',
        'go_to_feed': 'Ir para o feed',
        'feed_title': 'Feed 🐾',
        'no_posts': 'Nenhuma postagem ainda. Compartilhe algo para começar!',
        'sites_title': 'Sites favoritos',
        'reels_title': 'Reels e vídeos',
        'search_title': 'Brave Search',
        'search_prompt': 'Pesquisar na web via Brave',
        'search_button': 'Pesquisar',
        'nav_tiktok': 'TikTok',
        'nav_seollangji': 'Seollangji',
        'tiktok_title': 'TikTok Vídeos',
        'tiktok_subtitle': 'Veja os vídeos mais quentes sem sair do Sattsapp.',
        'tiktok_for_you': 'For You',
        'watch_now': 'Assistir agora',
        'seollangji_title': 'Seollangji',
        'seollangji_subtitle': 'Bate-papo AI inspirado em GPT-3 para ajudar você no seu fluxo.',
        'seollangji_prompt': 'Pergunte algo à Seollangji...',
        'seollangji_hint': 'Ela adora falar sobre TikTok, viral e conteúdo criativo.',
        'seollangji_welcome': 'Olá! Escreva algo para conversar com a Seollangji.',
        'subscribe': 'Inscrever',
        'subscribed': 'Inscrito',
        'like': 'Curtir',
        'favorite': 'Favoritar',
        'favorited': 'Favoritado',
        'repost': 'Repostar',
        'reposted': 'Repostado',
        'like': 'Curtir',
        'unlike': 'Descurtir',
        'favorite': 'Favoritar',
        'unfavorite': 'Desfavoritar',
        'unsubscribe': 'Cancelar inscrição',
        'comments': 'Comentários',
        'comment_placeholder': 'Escreva um comentário...',
        'post_comment': 'Comentar',
        'no_comments': 'Nenhum comentário ainda.',
        'no_tiktok': 'Nenhum vídeo TikTok disponível no momento.',
        'back': 'Voltar',
        'members_title': 'Membros',
        'message_placeholder': 'Mensagem...',
        'send_button': 'Enviar',
        'guest_intro': 'Faça login com Gmail ou continue explorando feed e reels grátis.',
        'user_id_label': 'Seu ID',
        'feed_preview': 'Veja o feed',
        'reels_preview': 'Veja os reels',
        'guest_preview': 'Você pode ver Feed e Reels sem criar conta.',
        'brave_desc': 'Pesquisa privada e rápida.',
        'github_desc': 'Explore código e projetos open source.',
        'instagram_desc': 'Inspiração visual e reels.',
        'youtube_desc': 'Vídeos e conteúdo criativo.',
        'no_reels': 'Ainda não há reels. Poste um vídeo ou use um YouTube ID para começar.',
        'login_note': 'Use seu Gmail para ter acesso completo ao Sattsapp.'
    },
    'en': {
        'title': 'Satsapp / Saeseob',
        'nav_home': 'Home',
        'nav_feed': 'Feed',
        'nav_reels': 'Reels',
        'nav_sites': 'Sites',
        'nav_search': 'Search',
        'nav_logout': 'Logout',
        'chats_title': 'Contacts / Chats',
        'new_chat': '+ New Chat',
        'no_chats': 'No chats yet. Create one and add friends.',
        'welcome_user': 'Welcome,',
        'welcome_subtitle': 'Share posts, watch reels and chat with your network in a modern interface.',
        'share_posts': 'What do you want to share?',
        'create_account': 'Create account with Gmail',
        'login_account': 'Login with Gmail',
        'gmail_prompt': 'Your Gmail',
        'name_prompt': 'Your name',
        'password_prompt': 'Strong password',
        'image_video_prompt': 'Image or video URL (optional)',
        'post_button': 'Post 🐾',
        'create_button': 'Create account with Gmail',
        'login_button': 'Login',
        'remember_cookies': 'We use cokyys to keep your session safe for up to 30 days.',
        'discover': 'Discover',
        'useful_sites': 'Useful sites',
        'explore_more': 'Explore more',
        'go_to_feed': 'Go to feed',
        'feed_title': 'Feed 🐾',
        'no_posts': 'No posts yet. Share something to get started!',
        'sites_title': 'Favorite sites',
        'reels_title': 'Reels & videos',
        'search_title': 'Brave Search',
        'search_prompt': 'Search the web with Brave',
        'search_button': 'Search',
        'nav_tiktok': 'TikTok',
        'nav_seollangji': 'Seollangji',
        'tiktok_title': 'TikTok Videos',
        'tiktok_subtitle': 'Watch the hottest videos without leaving the site.',
        'tiktok_for_you': 'For You',
        'watch_now': 'Watch now',
        'seollangji_title': 'Seollangji',
        'seollangji_subtitle': 'GPT-3 style AI chat companion for your viral feed.',
        'seollangji_prompt': 'Ask Seollangji something...',
        'seollangji_hint': 'She loves talking about TikTok, trends, and creative ideas.',
        'seollangji_welcome': 'Hey! Type a message to start chatting with Seollangji.',
        'subscribe': 'Subscribe',
        'subscribed': 'Subscribed',
        'like': 'Like',
        'favorite': 'Favorite',
        'favorited': 'Favorited',
        'repost': 'Repost',
        'reposted': 'Reposted',
        'like': 'Like',
        'unlike': 'Unlike',
        'favorite': 'Favorite',
        'unfavorite': 'Unfavorite',
        'unsubscribe': 'Unsubscribe',
        'comments': 'Comments',
        'comment_placeholder': 'Write a comment...',
        'post_comment': 'Comment',
        'no_comments': 'No comments yet.',
        'no_tiktok': 'No TikTok videos available right now.',
        'back': 'Back',
        'members_title': 'Members',
        'message_placeholder': 'Message...',
        'send_button': 'Send',
        'guest_intro': 'Login with Gmail or keep exploring feed and reels for free.',
        'user_id_label': 'Your ID',
        'feed_preview': 'See the feed',
        'reels_preview': 'See the reels',
        'guest_preview': 'You can view Feed and Reels without creating an account.',
        'brave_desc': 'Private, fast search.',
        'github_desc': 'Explore code and open source projects.',
        'instagram_desc': 'Visual inspiration and reels.',
        'youtube_desc': 'Videos and creative content.',
        'no_reels': 'No reels yet. Post a video or use a YouTube ID to get started.',
        'login_note': 'Use your Gmail to get full access to Sattsapp.'
    },
    'kr': {
        'title': 'Satsapp / Saeseob',
        'nav_home': '홈',
        'nav_feed': '피드',
        'nav_reels': '릴스',
        'nav_sites': '사이트',
        'nav_search': '검색',
        'nav_logout': '로그아웃',
        'chats_title': '연락처 / 채팅',
        'new_chat': '+ 새 채팅',
        'no_chats': '아직 채팅이 없습니다. 새로 만들고 친구를 추가하세요.',
        'welcome_user': '환영합니다,',
        'welcome_subtitle': '게시물을 공유하고, 릴스를 보고, 네트워크와 채팅하세요.',
        'share_posts': '무엇을 공유하고 싶나요?',
        'create_account': 'Gmail로 계정 만들기',
        'login_account': 'Gmail로 로그인',
        'gmail_prompt': 'Gmail',
        'name_prompt': '이름',
        'password_prompt': '강력한 비밀번호',
        'image_video_prompt': '이미지 또는 동영상 URL (선택 사항)',
        'post_button': '게시 🐾',
        'create_button': '계정 만들기 🐱',
        'login_button': '로그인',
        'remember_cookies': '30일까지 안전하게 세션을 유지하기 위해 cokyys를 사용합니다.',
        'discover': '발견',
        'useful_sites': '유용한 사이트',
        'explore_more': '더 탐색하기',
        'go_to_feed': '피드로 이동',
        'feed_title': '피드 🐾',
        'no_posts': '아직 게시물이 없습니다. 시작하려면 공유하세요!',
        'sites_title': '즐겨찾기 사이트',
        'reels_title': '릴스 및 비디오',
        'search_title': 'Brave 검색',
        'search_prompt': 'Brave로 웹 검색',
        'search_button': '검색',
        'nav_tiktok': '틱톡',
        'nav_seollangji': 'Seollangji',
        'tiktok_title': 'TikTok 비디오',
        'tiktok_subtitle': '사이트를 떠나지 않고 가장 인기 있는 영상을 감상하세요.',
        'tiktok_for_you': 'For You',
        'watch_now': '지금 보기',
        'seollangji_title': 'Seollangji',
        'seollangji_subtitle': '트렌디한 GPT-3 스타일 AI 채팅 도우미입니다.',
        'seollangji_prompt': 'Seollangji에게 물어보세요...',
        'seollangji_hint': '틱톡, 바이럴, 크리에이티브 아이디어에 대해 이야기하는 것을 좋아해요.',
        'seollangji_welcome': '안녕! Seollangji와 대화를 시작하려면 메시지를 작성하세요.',
        'subscribe': '구독',
        'subscribed': '구독 중',
        'like': '좋아요',
        'favorite': '즐겨찾기',
        'favorited': '즐겨찾기됨',
        'repost': '리포스트',
        'reposted': '리포스트됨',
        'like': '좋아요',
        'unlike': '좋아요 취소',
        'favorite': '즐겨찾기',
        'unfavorite': '즐겨찾기 취소',
        'unsubscribe': '구독 취소',
        'comments': '댓글',
        'comment_placeholder': '댓글을 작성하세요...',
        'post_comment': '댓글',
        'no_comments': '아직 댓글이 없습니다.',
        'no_tiktok': '현재 사용할 수 있는 TikTok 비디오가 없습니다.',
        'back': '뒤로',
        'members_title': '멤버',
        'message_placeholder': '메시지...',
        'send_button': '보내기',
        'guest_intro': 'Gmail로 로그인하거나 무료로 피드와 릴스를 계속 둘러보세요.',
        'user_id_label': 'ID',
        'feed_preview': '피드 보기',
        'reels_preview': '릴스 보기',
        'guest_preview': '계정을 만들지 않고도 Feed와 Reels를 볼 수 있습니다.',
        'brave_desc': '개인적이고 빠른 검색입니다.',
        'github_desc': '코드와 오픈 소스 프로젝트를 둘러보세요.',
        'instagram_desc': '시각적 영감과 릴스.',
        'youtube_desc': '비디오와 창의적인 콘텐츠.',
        'no_reels': '아직 릴스가 없습니다. 비디오를 게시하거나 YouTube ID를 사용하여 시작하세요.',
        'login_note': '전체 Sattsapp 접근을 위해 Gmail을 사용하세요.'
    },
    'zh': {
        'title': 'Satsapp / Saeseob',
        'nav_home': '首页',
        'nav_feed': '动态',
        'nav_reels': 'Reels',
        'nav_sites': '网站',
        'nav_search': '搜索',
        'nav_logout': '登出',
        'chats_title': '联系人 / 聊天',
        'new_chat': '+ 新聊天',
        'no_chats': '还没有聊天。创建一个并添加朋友。',
        'welcome_user': '欢迎,',
        'welcome_subtitle': '分享帖子，观看 Reels，并与您的网络聊天。',
        'share_posts': '你想分享什么？',
        'create_account': '使用 Gmail 创建帐户',
        'login_account': '使用 Gmail 登录',
        'gmail_prompt': '你的 Gmail',
        'name_prompt': '你的名字',
        'password_prompt': '强密码',
        'image_video_prompt': '图片或视频 URL（可选）',
        'post_button': '发布 🐾',
        'create_button': '创建帐户 🐱',
        'login_button': '登录',
        'remember_cookies': '我们使用 cokyys 将您的会话安全保存 30 天。',
        'discover': '发现',
        'useful_sites': '实用网站',
        'explore_more': '探索更多',
        'go_to_feed': '进入动态',
        'feed_title': '动态 🐾',
        'no_posts': '还没有帖子。分享一些内容开始吧！',
        'sites_title': '收藏网站',
        'reels_title': 'Reels 与视频',
        'search_title': 'Brave 搜索',
        'search_prompt': '使用 Brave 搜索网页',
        'search_button': '搜索',
        'nav_tiktok': 'TikTok',
        'nav_seollangji': 'Seollangji',
        'tiktok_title': 'TikTok 视频',
        'tiktok_subtitle': '无需离开网站即可观看最热门视频。',
        'tiktok_for_you': 'For You',
        'watch_now': '立即观看',
        'seollangji_title': 'Seollangji',
        'seollangji_subtitle': '基于 GPT-3 风格的 AI 聊天助手，为您的热点内容而生。',
        'seollangji_prompt': '向 Seollangji 提问...',
        'seollangji_hint': '她喜欢讨论 TikTok、趋势和创意点子。',
        'seollangji_welcome': '嗨！输入消息以开始与 Seollangji 聊天。',
        'subscribe': '订阅',
        'subscribed': '已订阅',
        'like': '点赞',
        'favorite': '收藏',
        'favorited': '已收藏',
        'repost': '转发',
        'reposted': '已转发',
        'like': '点赞',
        'unlike': '取消点赞',
        'favorite': '收藏',
        'unfavorite': '取消收藏',
        'unsubscribe': '取消订阅',
        'comments': '评论',
        'comment_placeholder': '写下评论...',
        'post_comment': '评论',
        'no_comments': '还没有评论。',
        'no_tiktok': '当前没有可用的 TikTok 视频。',
        'back': '返回',
        'members_title': '成员',
        'message_placeholder': '消息...',
        'send_button': '发送',
        'guest_intro': '用 Gmail 登录，或继续免费浏览 Feed 和 Reels。',
        'user_id_label': '您的 ID',
        'feed_preview': '查看动态',
        'reels_preview': '查看 Reels',
        'guest_preview': '无需创建帐户即可查看 Feed 和 Reels。',
        'brave_desc': '私人且快速的搜索。',
        'github_desc': '探索代码和开源项目。',
        'instagram_desc': '视觉灵感与 Reels。',
        'youtube_desc': '视频与创意内容。',
        'no_reels': '还没有 Reels。发布视频或使用 YouTube ID 开始。',
        'login_note': '使用 Gmail 以完全访问 Sattsapp。'
    },
    'ja': {
        'title': 'Satsapp / Saeseob',
        'nav_home': 'ホーム',
        'nav_feed': 'フィード',
        'nav_reels': 'リール',
        'nav_sites': 'サイト',
        'nav_search': '検索',
        'nav_logout': 'ログアウト',
        'chats_title': '連絡先 / チャット',
        'new_chat': '+ 新しいチャット',
        'no_chats': 'チャットがまだありません。作成して友達を追加してください。',
        'welcome_user': 'ようこそ、',
        'welcome_subtitle': '投稿を共有し、リールを見て、ネットワークとチャットできます。',
        'share_posts': '何を共有しますか？',
        'create_account': 'Gmailでアカウントを作成',
        'login_account': 'Gmailでログイン',
        'gmail_prompt': 'あなたの Gmail',
        'name_prompt': 'あなたの名前',
        'password_prompt': '強力なパスワード',
        'image_video_prompt': '画像または動画のURL（任意）',
        'post_button': '投稿する 🐾',
        'create_button': 'アカウント作成 🐱',
        'login_button': 'ログイン',
        'remember_cookies': 'cokyysを使ってセッションを最大30日間安全に保持します。',
        'discover': '発見',
        'useful_sites': '便利なサイト',
        'explore_more': 'もっと探索',
        'go_to_feed': 'フィードへ',
        'feed_title': 'フィード 🐾',
        'no_posts': 'まだ投稿がありません。始めるために何か共有しましょう！',
        'sites_title': 'お気に入りサイト',
        'reels_title': 'リールとビデオ',
        'search_title': 'Brave 検索',
        'search_prompt': 'Braveでウェブ検索',
        'search_button': '検索',
        'nav_tiktok': 'TikTok',
        'nav_seollangji': 'Seollangji',
        'tiktok_title': 'TikTok 動画',
        'tiktok_subtitle': 'サイトを離れずに人気の動画を楽しみましょう。',
        'tiktok_for_you': 'For You',
        'watch_now': '今すぐ視聴',
        'seollangji_title': 'Seollangji',
        'seollangji_subtitle': 'GPT-3 風の AI チャットコンパニオンです。',
        'seollangji_prompt': 'Seollangji に質問してください...',
        'seollangji_hint': 'TikTok、トレンド、創造的なアイデアについて話すのが大好きです。',
        'seollangji_welcome': 'こんにちは！メッセージを入力して Seollangji とのチャットを開始しましょう。',
        'subscribe': '購読',
        'subscribed': '購読済み',
        'like': 'いいね',
        'favorite': 'お気に入り',
        'favorited': 'お気に入り済み',
        'repost': 'リポスト',
        'reposted': 'リポスト済み',
        'like': 'いいね',
        'unlike': 'いいね解除',
        'favorite': 'お気に入り',
        'unfavorite': 'お気に入り解除',
        'unsubscribe': '購読解除',
        'comments': 'コメント',
        'comment_placeholder': 'コメントを書く...',
        'post_comment': 'コメント',
        'no_comments': 'まだコメントがありません。',
        'no_tiktok': '現在利用できるTikTok動画はありません。',
        'back': '戻る',
        'members_title': 'メンバー',
        'message_placeholder': 'メッセージ...',
        'send_button': '送信',
        'guest_intro': 'Gmailでログインするか、無料でフィードとリールを引き続き閲覧してください。',
        'user_id_label': 'あなたのID',
        'feed_preview': 'フィードを見る',
        'reels_preview': 'リールを見る',
        'guest_preview': 'アカウントを作成しなくても Feed と Reels を見ることができます。',
        'brave_desc': 'プライベートで高速な検索です。',
        'github_desc': 'コードとオープンソースプロジェクトを探索しましょう。',
        'instagram_desc': 'ビジュアルのインスピレーションとリール。',
        'youtube_desc': '動画とクリエイティブなコンテンツ。',
        'no_reels': 'まだリールがありません。動画を投稿するか YouTube ID を使用して始めましょう。',
        'login_note': '完全な Sattsapp アクセスのために Gmail を使用してください。'
    }
}


def get_lang():
    requested = request.args.get('lang', '').lower()
    if requested in LANGUAGES:
        return requested
    cookie_lang = request.cookies.get('lang', '')
    return cookie_lang if cookie_lang in LANGUAGES else 'pt'


def render_page(body, **context):
    lang = get_lang()
    text = TEXTS.get(lang, TEXTS['pt'])
    context.update({'lang': lang, 't': text, 'languages': LANGUAGES})
    rendered = render_template_string(BASE, body=body, **context)
    response = make_response(rendered)
    if 'lang' in request.args and request.args.get('lang', '').lower() in LANGUAGES:
        response.set_cookie('lang', request.args.get('lang').lower(), max_age=30*24*3600)
    return response


def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DB)
        db.row_factory = sqlite3.Row
    return db

def init_db():
    db = get_db()
    cur = db.cursor()
    cur.executescript('''
    CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY AUTOINCREMENT, email TEXT UNIQUE, name TEXT, password_hash TEXT);
    CREATE TABLE IF NOT EXISTS chats(id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, is_group INTEGER DEFAULT 0);
    CREATE TABLE IF NOT EXISTS chat_members(chat_id INTEGER, user_id INTEGER);
    CREATE TABLE IF NOT EXISTS messages(id INTEGER PRIMARY KEY AUTOINCREMENT, chat_id INTEGER, sender_id INTEGER, content TEXT, created_at INTEGER);
    CREATE TABLE IF NOT EXISTS posts(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, text TEXT, media_url TEXT, youtube_id TEXT, created_at INTEGER);
    CREATE TABLE IF NOT EXISTS likes(post_id INTEGER, user_id INTEGER, UNIQUE(post_id,user_id));
    CREATE TABLE IF NOT EXISTS favorites(post_id INTEGER, user_id INTEGER, UNIQUE(post_id,user_id));
    CREATE TABLE IF NOT EXISTS reposts(post_id INTEGER, user_id INTEGER, created_at INTEGER, UNIQUE(post_id,user_id));
    CREATE TABLE IF NOT EXISTS comments(id INTEGER PRIMARY KEY AUTOINCREMENT, post_id INTEGER, user_id INTEGER, content TEXT, created_at INTEGER);
    CREATE TABLE IF NOT EXISTS subscriptions(subscriber_id INTEGER, creator_id INTEGER, UNIQUE(subscriber_id,creator_id));
    CREATE TABLE IF NOT EXISTS tiktok_videos(id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT, author TEXT, tiktok_id TEXT, created_at INTEGER);
    ''')
    db.commit()
    _migrate_user_table(db)


def _migrate_user_table(db):
    cur = db.cursor()
    columns = [row[1] for row in cur.execute('PRAGMA table_info(users)').fetchall()]
    if 'email' not in columns:
        if 'phone' in columns:
            cur.execute('ALTER TABLE users RENAME TO users_old')
            cur.executescript('''
            CREATE TABLE users(id INTEGER PRIMARY KEY AUTOINCREMENT, email TEXT UNIQUE, name TEXT, password_hash TEXT);
            ''')
            cur.execute('INSERT INTO users(id,email,name) SELECT id, phone, name FROM users_old')
            cur.execute('DROP TABLE users_old')
            db.commit()
            columns = [row[1] for row in cur.execute('PRAGMA table_info(users)').fetchall()]
    if 'password_hash' not in columns:
        cur.execute('ALTER TABLE users ADD COLUMN password_hash TEXT')
        db.commit()


def format_post(db, post, user=None):
    media_url = post['media_url'] or ''
    lower_media = media_url.lower()
    data = dict(
        id=post['id'],
        text=post['text'],
        media_url=media_url,
        youtube_id=post['youtube_id'],
        name=post['name'],
        creator_id=post['user_id'],
        created_at=time.strftime('%Y-%m-%d %H:%M', time.localtime(post['created_at'])),
        is_video=bool(lower_media.endswith(('.mp4', '.webm', '.ogg', '.mov', '.m4v'))),
        is_image=bool(lower_media.endswith(('.jpg', '.jpeg', '.png', '.gif'))),
        like_count=db.execute('SELECT COUNT(*) FROM likes WHERE post_id=?', (post['id'],)).fetchone()[0],
        favorite_count=db.execute('SELECT COUNT(*) FROM favorites WHERE post_id=?', (post['id'],)).fetchone()[0],
        repost_count=db.execute('SELECT COUNT(*) FROM reposts WHERE post_id=?', (post['id'],)).fetchone()[0],
        comment_count=db.execute('SELECT COUNT(*) FROM comments WHERE post_id=?', (post['id'],)).fetchone()[0],
        comments=[
            dict(id=c['id'], user_name=c['name'], content=c['content'], created_at=time.strftime('%Y-%m-%d %H:%M', time.localtime(c['created_at'])))
            for c in db.execute('SELECT c.*, u.name FROM comments c JOIN users u ON u.id=c.user_id WHERE c.post_id=? ORDER BY c.created_at DESC LIMIT 4', (post['id'],)).fetchall()
        ]
    )
    if user:
        data['user_liked'] = bool(db.execute('SELECT 1 FROM likes WHERE post_id=? AND user_id=?', (post['id'], user['id'])).fetchone())
        data['user_favorited'] = bool(db.execute('SELECT 1 FROM favorites WHERE post_id=? AND user_id=?', (post['id'], user['id'])).fetchone())
        data['user_reposted'] = bool(db.execute('SELECT 1 FROM reposts WHERE post_id=? AND user_id=?', (post['id'], user['id'])).fetchone())
        data['subscribed'] = bool(db.execute('SELECT 1 FROM subscriptions WHERE subscriber_id=? AND creator_id=?', (user['id'], post['user_id'])).fetchone())
        data['can_subscribe'] = user['id'] != post['user_id']
    else:
        data['user_liked'] = False
        data['user_favorited'] = False
        data['user_reposted'] = False
        data['subscribed'] = False
        data['can_subscribe'] = False
    return data


def get_tiktok_embed(video_id):
    return f'https://www.tiktok.com/embed/v2/{video_id}'


def format_tiktok_video(v):
    thumbnail = f'https://via.placeholder.com/480x320.png?text={v["title"].replace(" ", "+")}'
    if 'thumbnail_url' in v.keys() and v['thumbnail_url']:
        thumbnail = v['thumbnail_url']
    video_url = f'https://www.tiktok.com/@{v["author"][1:]}/video/{v["tiktok_id"]}'
    if 'video_url' in v.keys() and v['video_url']:
        video_url = v['video_url']
    return {
        'id': v['id'],
        'title': v['title'],
        'author': v['author'],
        'video_url': video_url,
        'thumbnail_url': thumbnail,
        'created_at': time.strftime('%Y-%m-%d', time.localtime(v['created_at'])),
        'embed_src': get_tiktok_embed(v['tiktok_id']) if 'tiktok_id' in v.keys() else None
    }


def ensure_tiktok_videos(db):
    count = db.execute('SELECT COUNT(*) FROM tiktok_videos').fetchone()[0]
    if count == 0:
        samples = [
            ('Cats doing tricks', '@catlover', '7201109574512788773'),
            ('Dance challenge', '@danceofficial', '7208928123456789012'),
            ('Funny pets', '@petstar', '7190001112223334444'),
        ]
        cur = db.cursor()
        now = int(time.time())
        for title, author, tiktok_id in samples:
            cur.execute('INSERT INTO tiktok_videos(title,author,tiktok_id,created_at) VALUES (?,?,?,?)', (title, author, tiktok_id, now))
        db.commit()


def generate_seollangji_reply(user_name, content):
    content_norm = (content or '').strip().lower()
    if not content_norm:
        return 'Meow! Diga algo para começar a nossa conversa.'
    if any(greet in content_norm for greet in ['hi', 'hello', 'hey', 'oi', 'olá', '안녕', 'こんにちは', '你好']):
        return f'Olá {user_name}! Sou a Seollangji, sua ajudante felina com energia de GPT-3. 😊'
    if any(word in content_norm for word in ['tiktok', 'reel', 'vídeo', 'video', 'viral']):
        return 'Quer ver os TikToks mais quentes? Eu trouxe os melhores vídeos direto para a tela, sem sair do site.'
    if any(word in content_norm for word in ['like', 'curtir', 'favorito', '좋아요', 'favorite']):
        return 'Eu adoro quando as pessoas interagem. Clique, curta e compartilhe os melhores momentos!'
    if any(word in content_norm for word in ['help', 'ajuda', '도와줘', '助けて', '帮助']):
        return 'Fale comigo sobre ideias criativas, tendências ou sobre o que está bombando hoje.'
    return 'Seollangji aqui! Me conta mais e eu te ajudo a encontrar o conteúdo mais legal.'

@app.teardown_appcontext
def close_connection(_exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

### Simple templates (embedded) ###
BASE = '''
<!doctype html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{{ t['title'] }}</title>
<style>
:root{--bg:#f7eefc;--card:#ffffff;--primary:#7b2cbf;--primary-dark:#6b27e2;--text:#2c003f;--muted:#77599c;}
*{box-sizing:border-box}
body{font-family:'Segoe UI',Roboto,Helvetica,Arial,sans-serif;margin:0;padding:0;background:linear-gradient(180deg,#f7eefc 0%,#f0e0ff 45%,#ffffff 100%);color:var(--text)}
header{background:radial-gradient(circle at top left, rgba(255,255,255,.18), transparent 32%),var(--primary);color:#fff;padding:20px 24px;box-shadow:0 18px 40px rgba(0,0,0,.12)}
header strong{font-size:1.1rem}
nav{display:flex;flex-wrap:wrap;gap:14px;margin-top:14px;align-items:center}
a,a:visited{color:#f4e6ff;text-decoration:none;font-weight:600}
a:hover{color:#ffffff;text-decoration:underline}
main{padding:24px;display:grid;grid-template-columns:280px minmax(340px,1fr)280px;gap:22px}
.col{border-radius:20px;background:var(--card);padding:20px;box-shadow:0 18px 40px rgba(123,44,191,.08)}
.left{max-height:calc(100vh - 140px);overflow:auto}
.center{min-width:320px}
.right{max-height:calc(100vh - 140px);overflow:auto}
.msg{border-bottom:1px solid #f0e1ff;padding:12px 10px 8px;margin-bottom:12px;border-radius:16px}
.me{background:#e8d8ff;padding:10px;border-radius:14px;display:inline-block}
.them{background:#f7efff;padding:10px;border-radius:14px;display:inline-block}
button,input,textarea{font:inherit}
input,textarea{border:1px solid #d1a9ff;border-radius:14px;padding:12px;margin-top:10px;width:100%;box-sizing:border-box}
button{background:var(--primary);color:#fff;border:none;padding:14px 18px;border-radius:16px;cursor:pointer;transition:background .2s,transform .2s}
button:hover{background:var(--primary-dark);transform:translateY(-1px)}
textarea{resize:vertical;min-height:120px}
.card{border:1px solid rgba(234,214,255,.8);background:#fcf5ff;border-radius:24px;padding:20px;margin-bottom:20px}
.page-card{border-radius:24px;background:linear-gradient(180deg,#f8e8ff 0%,#fdf7ff 100%);padding:24px;margin-bottom:24px;border:1px solid rgba(123,44,191,.15)}
.site-card{display:block;padding:20px;border-radius:22px;background:linear-gradient(180deg,#f4e6ff,#faf7ff);border:1px solid rgba(123,44,191,.18);text-decoration:none;color:var(--text);transition:transform .2s,box-shadow .2s}
.site-card:hover{transform:translateY(-3px);box-shadow:0 18px 36px rgba(123,44,191,.12)}
.feature-card{border-radius:24px;background:linear-gradient(180deg,#fff7ff,#f2ecff);border:1px solid rgba(123,44,191,.18);padding:24px;margin-bottom:24px;box-shadow:0 16px 36px rgba(123,44,191,.08)}
.video-card{border-radius:22px;background:linear-gradient(180deg,#faf4ff,#f8f0ff);border:1px solid rgba(123,44,191,.12);overflow:hidden;}
.video-card iframe,.feature-card iframe{border-radius:18px}
.badge{display:inline-block;padding:6px 12px;border-radius:999px;background:rgba(255,255,255,.28);color:#fff;font-size:.85rem;margin-right:8px}
.grid{display:grid;gap:18px;grid-template-columns:repeat(auto-fit,minmax(240px,1fr))}
small{color:var(--muted)}
@media(max-width:980px){main{grid-template-columns:1fr}}
</style>
</head><body>
<header><div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap"><div><strong>🐾 Sattsapp (Saeseob)</strong> — {{ t['feed_title'] }} / {{ t['reels_title'] }}</div><nav>
<a href="/?lang={{ lang }}">{{ t['nav_home'] }}</a>
<a href="/feed?lang={{ lang }}">{{ t['nav_feed'] }}</a>
<a href="/reels?lang={{ lang }}">{{ t['nav_reels'] }}</a>
<a href="/sites?lang={{ lang }}">{{ t['nav_sites'] }}</a>
<a href="/search?lang={{ lang }}">{{ t['nav_search'] }}</a>
<a href="/tiktok?lang={{ lang }}">{{ t['nav_tiktok'] }}</a>
<a href="/seollangji?lang={{ lang }}">{{ t['nav_seollangji'] }}</a>
<a href="/logout?lang={{ lang }}">{{ t['nav_logout'] }}</a>
</nav></div>
<div style="margin-top:12px;display:flex;gap:12px;flex-wrap:wrap;align-items:center">
    <div style="color:#eef0ff;font-size:0.95rem">{{ t['guest_preview'] }}</div>
    <form action="{{ request.path }}" method="get" style="margin:0;display:flex;gap:10px;align-items:center">
        <label for="lang" style="color:#f4e6ff;">🌐</label>
        <select id="lang" name="lang" onchange="this.form.submit()" style="border-radius:14px;padding:9px;border:1px solid rgba(255,255,255,.4);background:rgba(255,255,255,.12);color:#fff">
            {% for code, name in languages.items() %}
                <option value="{{ code }}" {% if code==lang %}selected{% endif %}>{{ name }}</option>
            {% endfor %}
        </select>
    </form>
</div>
</header>
<main>{{ body|safe }}</main>
</body></html>'''

INDEX_BODY = '''
<div class="col left">
    <h3>{{ t['chats_title'] }} 😺</h3>
    <a href="/new_chat?lang={{ lang }}">{{ t['new_chat'] }}</a>
    <hr>
    {% if chats %}
        {% for c in chats %}
            <div><a href="/chat/{{c['id']}}?lang={{ lang }}">🐱 {{c['name']}}</a></div>
        {% endfor %}
    {% else %}
        <div>{{ t['no_chats'] }}</div>
    {% endif %}
</div>
<div class="col center">
    {% if user %}
        <div class="page-card">
            <h2>{{ t['welcome_user'] }} {{user['name']}}</h2>
            <small>{{ t['user_id_label'] }}: {{user['id']}}</small>
            <p>{{ t['welcome_subtitle'] }}</p>
        </div>
        <div class="card">
            <form action="/post?lang={{ lang }}" method="post">
                <textarea name="text" rows=4 placeholder="{{ t['share_posts'] }}"></textarea>
                <input name="youtube" placeholder="YouTube ID (optional)">
                <input name="media" placeholder="{{ t['image_video_prompt'] }}">
                <button type="submit">{{ t['post_button'] }}</button>
            </form>
        </div>
        <h3>{{ t['feed_title'] }}</h3>
        {% if lastmsg %}
            {% for m in lastmsg %}
                <div class="msg"><strong>{{m['chat_name']}}</strong><br><small>{{m['sender_name']}}</small><div>{{m['content']}}</div></div>
            {% endfor %}
        {% else %}
            <div class="card">{{ t['no_posts'] }}</div>
        {% endif %}
    {% else %}
        <div class="page-card">
            <h2>{{ t['create_account'] }}</h2>
            <p>{{ t['guest_intro'] }}</p>
        </div>
        <div class="card">
            <h3>{{ t['create_account'] }}</h3>
            <form action="/register?lang={{ lang }}" method="post">
                <input name="email" type="email" placeholder="{{ t['gmail_prompt'] }}" required>
                <input name="name" placeholder="{{ t['name_prompt'] }}" required>
                <input name="password" type="password" placeholder="{{ t['password_prompt'] }}" required>
                <button type="submit">{{ t['create_button'] }}</button>
            </form>
        </div>
        <div class="card">
            <h3>{{ t['login_account'] }}</h3>
            <form action="/login?lang={{ lang }}" method="post">
                <input name="email" type="email" placeholder="{{ t['gmail_prompt'] }}" required>
                <input name="password" type="password" placeholder="{{ t['password_prompt'] }}" required>
                <button type="submit">{{ t['login_button'] }}</button>
            </form>
        </div>
        <div class="card">
            <small>{{ t['remember_cookies'] }}</small>
        </div>
        <div class="card">
            <h4>{{ t['feed_preview'] }}</h4>
            {% for p in feed_preview %}
                <div style="margin-bottom:10px"><strong>{{ p['name'] }}</strong><br><small>{{ p['created_at'] }}</small><div>{{ p['text'][:60] }}...</div></div>
            {% endfor %}
            <a href="/feed?lang={{ lang }}">{{ t['feed_preview'] }}</a>
        </div>
        <div class="card">
            <h4>{{ t['reels_preview'] }}</h4>
            <a href="/reels?lang={{ lang }}">{{ t['reels_preview'] }}</a>
        </div>
    {% endif %}
</div>
<div class="col right">
    <h3>{{ t['discover'] }}</h3>
    <div class="grid">
        <a class="site-card" href="/sites?lang={{ lang }}">{{ t['useful_sites'] }}</a>
        <a class="site-card" href="/reels?lang={{ lang }}">{{ t['reels_title'] }}</a>
    </div>
    <div class="card">
        <h4>{{ t['explore_more'] }}</h4>
        <p>{{ t['guest_preview'] }}</p>
        <a href="/feed?lang={{ lang }}">{{ t['go_to_feed'] }}</a>
    </div>
</div>
'''

FEED_BODY = '''
<div class="center">
    <h2>{{ t['feed_title'] }}</h2>
    {% if posts %}
        {% for p in posts %}
            <div class="card">
                <div><strong>{{p['name']}}</strong> <small>{{p['created_at']}}</small></div>
                <div>{{p['text']}}</div>
                {% if p['media_url'] %}
                    <div><img src="{{p['media_url']}}" style="max-width:100%;border-radius:14px"></div>
                {% endif %}
                {% if p['youtube_id'] %}
                    <div style="margin-top:12px"><iframe width="100%" height="315" src="https://www.youtube.com/embed/{{p['youtube_id']}}" frameborder="0" allowfullscreen></iframe></div>
                {% endif %}
            </div>
        {% endfor %}
    {% else %}
        <div class="card">{{ t['no_posts'] }}</div>
    {% endif %}
</div>
'''

SITES_BODY = '''
<div class="center">
    <div class="page-card">
        <h2>{{ t['sites_title'] }}</h2>
        <p>{{ t['discover'] }} {{ t['useful_sites'] }}.</p>
    </div>
    <div class="grid">
        <a class="site-card" href="https://brave.com" target="_blank">
            <strong>Brave</strong>
            <p>{{ t['brave_desc'] }}</p>
        </a>
        <a class="site-card" href="https://github.com" target="_blank">
            <strong>GitHub</strong>
            <p>{{ t['github_desc'] }}</p>
        </a>
        <a class="site-card" href="https://www.instagram.com" target="_blank">
            <strong>Instagram</strong>
            <p>{{ t['instagram_desc'] }}</p>
        </a>
        <a class="site-card" href="https://www.youtube.com" target="_blank">
            <strong>YouTube</strong>
            <p>{{ t['youtube_desc'] }}</p>
        </a>
    </div>
</div>
'''

REELS_BODY = '''
<div class="center">
    <div class="page-card">
        <h2>{{ t['reels_title'] }}</h2>
        <p>{{ t['welcome_subtitle'] }}</p>
    </div>
    <div class="grid">
        {% if reels %}
            {% for p in reels %}
                <div class="card">
                    <div><strong>{{p['name']}}</strong> <small>{{p['created_at']}}</small></div>
                    {% if p['media_url'] %}
                        <div style="margin-top:14px"><img src="{{p['media_url']}}" style="width:100%;border-radius:16px"></div>
                    {% endif %}
                    {% if p['youtube_id'] %}
                        <div style="margin-top:14px"><iframe width="100%" height="220" src="https://www.youtube.com/embed/{{p['youtube_id']}}" frameborder="0" allowfullscreen></iframe></div>
                    {% endif %}
                    <div style="margin-top:12px">{{p['text']}}</div>
                </div>
            {% endfor %}
        {% else %}
            <div class="card">{{ t['no_reels'] }}</div>
        {% endif %}
    </div>
</div>
'''

TIKTOK_BODY = '''
<div class="center">
    <div class="page-card">
        <h2>{{ t['tiktok_title'] }}</h2>
        <p>{{ t['tiktok_subtitle'] }}</p>
        <div style="display:flex;flex-wrap:wrap;gap:10px;margin-top:16px">
            <span class="badge">🔥 {{ t['tiktok_for_you'] }}</span>
            <span class="badge">✨ Viral</span>
            <span class="badge">🎵 Trending</span>
        </div>
    </div>
    {% if videos %}
        <div class="feature-card">
            <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:14px;flex-wrap:wrap">
                <div>
                    <h3>{{ videos[0]['title'] }}</h3>
                    <div style="margin-top:8px;color:var(--muted);">{{ videos[0]['author'] }} · {{ videos[0]['created_at'] }}</div>
                </div>
                <a href="{{ videos[0]['video_url'] }}" target="_blank" style="background:var(--primary);color:#fff;border-radius:999px;padding:12px 18px;text-decoration:none;font-weight:700;">{{ t['watch_now'] }}</a>
            </div>
            <div style="margin-top:20px;">
                {% if videos[0]['embed_src'] %}
                    <iframe width="100%" height="420" src="{{ videos[0]['embed_src'] }}" frameborder="0" allow="autoplay; fullscreen" allowfullscreen></iframe>
                {% else %}
                    <a href="{{ videos[0]['video_url'] }}" target="_blank"><img src="{{ videos[0]['thumbnail_url'] }}" alt="{{ videos[0]['title'] }}" style="width:100%;border-radius:18px"></a>
                {% endif %}
            </div>
        </div>
        <div class="grid">
            {% for v in videos[1:] %}
                <div class="video-card">
                    {% if v['embed_src'] %}
                        <iframe width="100%" height="280" src="{{ v['embed_src'] }}" frameborder="0" allow="autoplay; fullscreen" allowfullscreen></iframe>
                    {% else %}
                        <a href="{{ v['video_url'] }}" target="_blank"><img src="{{ v['thumbnail_url'] }}" alt="{{ v['title'] }}" style="width:100%;height:auto;display:block"></a>
                    {% endif %}
                    <div style="padding:18px">
                        <strong>{{ v['title'] }}</strong>
                        <div style="margin-top:8px;color:var(--muted);">{{ v['author'] }}</div>
                        <small>{{ v['created_at'] }}</small>
                        <div style="margin-top:12px;color:var(--primary);font-weight:700">{{ t['watch_now'] }}</div>
                    </div>
                </div>
            {% endfor %}
        </div>
    {% else %}
        <div class="card">{{ t['no_tiktok'] }}</div>
    {% endif %}
</div>
'''

CHAT_BODY = '''
<div class="left">
    <a href="/?lang={{ lang }}">{{ t['back'] }}</a>
    <h4>{{ t['members_title'] }}</h4>
    {% for m in members %}<div>🐈 {{m['name']}}</div>{% endfor %}
</div>
<div class="center">
    <h3>{{chat['name']}}</h3>
    <div id="messages">
        {% for msg in messages %}
            <div class="msg"><small>{{msg['created_at']}} - {{msg['sender_name']}}</small><div class="{% if user and msg['sender_id']==user['id'] %}me{% else %}them{% endif %}">{{msg['content']}}</div></div>
        {% endfor %}
    </div>
    <form action="/chat/{{chat['id']}}/send" method="post">
        <input name="content" placeholder="{{ t['message_placeholder'] }}">
        <button type="submit">{{ t['send_button'] }}</button>
    </form>
</div>
'''

SEOLLANGJI_BODY = '''
<div class="left">
    <div class="page-card">
        <h3>{{ t['seollangji_title'] }}</h3>
        <p>{{ t['seollangji_subtitle'] }}</p>
    </div>
    <div class="card">
        <strong>Seollangji</strong>
        <p>{{ t['seollangji_hint'] }}</p>
    </div>
</div>
<div class="center">
    <div class="page-card">
        <h2>{{ t['seollangji_title'] }}</h2>
        <p>{{ t['seollangji_subtitle'] }}</p>
    </div>
    <div class="card">
        {% if messages %}
            {% for msg in messages %}
                <div class="msg"><small>{{msg['created_at']}} - {{ msg['sender'] }}</small><div class="{% if msg['sender']=='You' %}me{% else %}them{% endif %}">{{ msg['content'] }}</div></div>
            {% endfor %}
        {% else %}
            <div class="card">{{ t['seollangji_welcome'] }}</div>
        {% endif %}
    </div>
    <form action="/seollangji/send?lang={{ lang }}" method="post">
        <input name="content" placeholder="{{ t['seollangji_prompt'] }}">
        <button type="submit">{{ t['send_button'] }}</button>
    </form>
</div>
'''

SEARCH_BODY = '''
<h2>{{ t['search_title'] }} 🐱‍👤</h2>
<p>{{ t['discover'] }}</p>
<form action="https://search.brave.com/search" method="get" target="_blank">
    <input name="q" placeholder="{{ t['search_prompt'] }}" style="width:60%"><button type="submit">{{ t['search_button'] }}</button>
</form>
'''

### Routes ###
@app.route('/')
def index():
    lang = get_lang()
    text = TEXTS.get(lang, TEXTS['pt'])
    db = get_db()
    user = None
    if 'user_id' in session:
        user = db.execute('SELECT * FROM users WHERE id=?', (session['user_id'],)).fetchone()
    chats = db.execute('SELECT * FROM chats').fetchall()
    lastmsg = db.execute('''SELECT m.*, c.name as chat_name, u.name as sender_name FROM messages m
                             LEFT JOIN chats c ON c.id=m.chat_id
                             LEFT JOIN users u ON u.id=m.sender_id
                             ORDER BY m.created_at DESC LIMIT 10''').fetchall()
    feed_preview = db.execute('SELECT p.*, u.name FROM posts p LEFT JOIN users u ON u.id=p.user_id ORDER BY p.created_at DESC LIMIT 3').fetchall()
    body = render_template_string(INDEX_BODY, user=user, chats=chats, lastmsg=lastmsg, feed_preview=feed_preview, t=text, lang=lang)
    return render_page(body)

@app.route('/register', methods=['POST'])
def register():
    email = request.form.get('email', '').strip().lower()
    name = request.form.get('name', '').strip() or email
    password = request.form.get('password', '')
    if not email or not password:
        return 'Email e senha são obrigatórios.'
    db = get_db()
    existing = db.execute('SELECT * FROM users WHERE email=?', (email,)).fetchone()
    if existing:
        return 'Este Gmail já está em uso. Use outro ou faça login.'
    password_hash = generate_password_hash(password)
    cur = db.cursor()
    cur.execute('INSERT INTO users(email,name,password_hash) VALUES (?,?,?)', (email, name, password_hash))
    db.commit()
    user_id = cur.lastrowid
    session.permanent = True
    session['user_id'] = user_id
    return redirect(url_for('index', lang=get_lang()))

@app.route('/login', methods=['POST'])
def login():
    email = request.form.get('email', '').strip().lower()
    password = request.form.get('password', '')
    db = get_db()
    user = db.execute('SELECT * FROM users WHERE email=?', (email,)).fetchone()
    if not user or not check_password_hash(user['password_hash'], password):
        return 'Login falhou. Verifique o Gmail e a senha.'
    session.permanent = True
    session['user_id'] = user['id']
    return redirect(url_for('index', lang=get_lang()))

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index', lang=get_lang()))

@app.route('/new_chat', methods=['GET','POST'])
def new_chat():
    if 'user_id' not in session:
        return redirect('/')
    db = get_db()
    if request.method == 'POST':
        name = request.form.get('name') or 'Chat felino'
        cur = db.cursor()
        cur.execute('INSERT INTO chats(name,is_group) VALUES (?,?)', (name, 1))
        cid = cur.lastrowid
        cur.execute('INSERT INTO chat_members(chat_id,user_id) VALUES (?,?)', (cid, session['user_id']))
        db.commit()
        return redirect(url_for('chat', chat_id=cid, lang=get_lang()))
    lang = get_lang()
    text = TEXTS.get(lang, TEXTS['pt'])
    body = render_template_string('<div class="card"><h3>{{ t["new_chat"] }}</h3><form method="post"><input name="name" placeholder="{{ t["name_prompt"] }}"><button type="submit">{{ t["create_button"] }}</button></form></div>', t=text, lang=lang)
    return render_page(body)

@app.route('/chat/<int:chat_id>')
def chat(chat_id):
    lang = get_lang()
    text = TEXTS.get(lang, TEXTS['pt'])
    db = get_db()
    user = db.execute('SELECT * FROM users WHERE id=?', (session.get('user_id'),)).fetchone()
    chat_data = db.execute('SELECT * FROM chats WHERE id=?', (chat_id,)).fetchone()
    messages = db.execute('SELECT m.*, u.name as sender_name FROM messages m LEFT JOIN users u ON u.id=m.sender_id WHERE m.chat_id=? ORDER BY m.created_at', (chat_id,)).fetchall()
    members = db.execute('SELECT u.* FROM users u JOIN chat_members cm ON cm.user_id=u.id WHERE cm.chat_id=?', (chat_id,)).fetchall()
    body = render_template_string(CHAT_BODY, chat=chat_data, messages=messages, members=members, user=user, t=text, lang=lang)
    return render_page(body, user=user)

@app.route('/chat/<int:chat_id>/send', methods=['POST'])
def chat_send(chat_id):
    if 'user_id' not in session:
        return redirect('/')
    content = request.form.get('content')
    db = get_db()
    cur = db.cursor()
    cur.execute('INSERT INTO messages(chat_id,sender_id,content,created_at) VALUES (?,?,?,?)', (chat_id, session['user_id'], content, int(time.time())))
    db.commit()
    return redirect(url_for('chat', chat_id=chat_id, lang=get_lang()))

@app.route('/post', methods=['POST'])
def post():
    if 'user_id' not in session:
        return redirect('/')
    text = request.form.get('text')
    media = request.form.get('media')
    youtube = request.form.get('youtube')
    db = get_db()
    cur = db.cursor()
    cur.execute('INSERT INTO posts(user_id,text,media_url,youtube_id,created_at) VALUES (?,?,?,?,?)', (session['user_id'], text, media, youtube, int(time.time())))
    db.commit()
    return redirect(url_for('feed', lang=get_lang()))

@app.route('/feed')
def feed():
    lang = get_lang()
    text = TEXTS.get(lang, TEXTS['pt'])
    db = get_db()
    posts = db.execute('SELECT p.*, u.name FROM posts p LEFT JOIN users u ON u.id=p.user_id ORDER BY p.created_at DESC').fetchall()
    def fmt(p):
        return dict(id=p['id'], text=p['text'], media_url=p['media_url'], youtube_id=p['youtube_id'], name=p['name'], created_at=time.strftime('%Y-%m-%d %H:%M', time.localtime(p['created_at'])))
    posts = [fmt(p) for p in posts]
    body = render_template_string(FEED_BODY, posts=posts, t=text, lang=lang)
    return render_page(body)

@app.route('/reels')
def reels():
    lang = get_lang()
    text = TEXTS.get(lang, TEXTS['pt'])
    db = get_db()
    posts = db.execute('SELECT p.*, u.name FROM posts p LEFT JOIN users u ON u.id=p.user_id WHERE (p.youtube_id IS NOT NULL AND p.youtube_id != "") OR (p.media_url IS NOT NULL AND p.media_url != "") ORDER BY p.created_at DESC').fetchall()
    def fmt(p):
        return dict(id=p['id'], text=p['text'], media_url=p['media_url'], youtube_id=p['youtube_id'], name=p['name'], created_at=time.strftime('%Y-%m-%d %H:%M', time.localtime(p['created_at'])))
    reels = [fmt(p) for p in posts]
    body = render_template_string(REELS_BODY, reels=reels, t=text, lang=lang)
    return render_page(body)

@app.route('/sites')
def sites_page():
    lang = get_lang()
    text = TEXTS.get(lang, TEXTS['pt'])
    body = render_template_string(SITES_BODY, t=text, lang=lang)
    return render_page(body)

@app.route('/search')
def search_page():
    lang = get_lang()
    text = TEXTS.get(lang, TEXTS['pt'])
    body = render_template_string(SEARCH_BODY, t=text, lang=lang)
    return render_page(body)

@app.route('/tiktok')
def tiktok_page():
    lang = get_lang()
    text = TEXTS.get(lang, TEXTS['pt'])
    db = get_db()
    ensure_tiktok_videos(db)
    videos = db.execute('SELECT * FROM tiktok_videos ORDER BY created_at DESC').fetchall()
    videos = [format_tiktok_video(v) for v in videos]
    body = render_template_string(TIKTOK_BODY, videos=videos, t=text, lang=lang)
    return render_page(body)

@app.route('/seollangji')
def seollangji_page():
    lang = get_lang()
    text = TEXTS.get(lang, TEXTS['pt'])
    messages = session.get('seollangji_messages', [])
    body = render_template_string(SEOLLANGJI_BODY, messages=messages, t=text, lang=lang)
    return render_page(body)

@app.route('/seollangji/send', methods=['POST'])
def seollangji_send():
    if 'user_id' not in session:
        return redirect('/')
    user = get_db().execute('SELECT * FROM users WHERE id=?', (session['user_id'],)).fetchone()
    user_name = user['name'] if user else 'amigo'
    content = request.form.get('content', '')
    reply = generate_seollangji_reply(user_name, content)
    messages = session.get('seollangji_messages', [])
    messages.append({'sender': 'You', 'content': content, 'created_at': time.strftime('%Y-%m-%d %H:%M')})
    messages.append({'sender': 'Seollangji', 'content': reply, 'created_at': time.strftime('%Y-%m-%d %H:%M')})
    session['seollangji_messages'] = messages
    return redirect(url_for('seollangji_page', lang=get_lang()))

if __name__ == '__main__':
    with app.app_context():
        init_db()
    app.run(debug=True, port=5000)
