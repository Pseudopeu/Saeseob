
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
from urllib.parse import urlparse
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
        'tiktok_title': 'TikTok',
        'tiktok_subtitle': 'Assista vídeos curtos e virais direto no Sattsapp.',
        'tiktok_for_you': 'Para você',
        'watch_now': 'Assistir agora',
        'no_tiktok_videos': 'Ainda não há vídeos do TikTok. Volte mais tarde.',
        'like_button': 'Curtir',
        'unlike_button': 'Descurtir',
        'favorite_button': 'Favorito',
        'unfavorite_button': 'Remover favorito',
        'repost_button': 'Repostar',
        'subscribe_button': 'Seguir',
        'subscribed_button': 'Seguindo',
        'comment_button': 'Comentar',
        'comment_placeholder': 'Adicione um comentário...',
        'go_to_feed': 'Ir para o feed',
        'feed_title': 'Feed 🐾',
        'no_posts': 'Nenhuma postagem ainda. Compartilhe algo para começar!',
        'sites_title': 'Sites favoritos',
        'reels_title': 'Reels e vídeos',
        'search_title': 'Brave Search',
        'search_prompt': 'Pesquisar na web via Brave',
        'search_button': 'Pesquisar',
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
        'login_note': 'Use seu Gmail para ter acesso completo ao Sattsapp.',
        'nav_seollangji': 'Seollangji',
        'nav_discussions': 'Discussões',
        'seollangji_title': 'Chat Seollangji',
        'seollangji_subtitle': 'Converse com a assistente felina do Sattsapp.',
        'seollangji_hint': 'Pergunte sobre vídeos, ideias criativas ou apenas diga oi.',
        'seollangji_prompt': 'Digite sua mensagem para Seollangji...',
        'seollangji_welcome': 'Fale comigo, e eu lhe respondo com dicas e conteúdo legal.',
        'discussions_title': 'Discussões da Galera',
        'discussions_subtitle': 'Entre na sala de bate-papo onde todos podem falar, curtir e comentar.',
        'discussions_prompt': 'Compartilhe seu desabafo ou opinião aqui...',
        'discussions_welcome': 'Entre na conversa e participe da discussão com todos!'
    },
    'en': {
        'title': 'Satsapp / Saeseob',
        'nav_home': 'Home',
        'nav_feed': 'Feed',
        'nav_reels': 'Reels',
        'nav_tiktok': 'TikTok',
        'nav_seollangji': 'Seollangji',
        'nav_sites': 'Sites',
        'nav_search': 'Search',
        'nav_logout': 'Logout',
        'seollangji_title': 'Seollangji Chat',
        'seollangji_subtitle': 'Chat with the feline assistant on Sattsapp.',
        'seollangji_hint': 'Ask for video ideas, creative tips, or say hello.',
        'seollangji_prompt': 'Type a message for Seollangji...',
        'seollangji_welcome': 'Hello! Ask me anything and I will answer with fun content tips.',
        'nav_discussions': 'Discussions',
        'discussions_title': 'Community Discussions',
        'discussions_subtitle': 'Jump into the room to talk, vent and react with everyone.',
        'discussions_prompt': 'Share your opinion, rant or reaction...',
        'discussions_welcome': 'Join the conversation and contribute to the community buzz!',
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
        'explore_more': 'Explore more',
        'go_to_feed': 'Go to feed',
        'feed_title': 'Feed 🐾',
        'no_posts': 'No posts yet. Share something to get started!',
        'sites_title': 'Favorite sites',
        'reels_title': 'Reels & videos',
        'search_title': 'Brave Search',
        'search_prompt': 'Search the web with Brave',
        'search_button': 'Search',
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
        'no_tiktok_videos': 'No TikTok videos are available yet. Check back soon.',
        'tiktok_title': 'TikTok',
        'tiktok_subtitle': 'Watch trending short videos from creators.',
        'nav_discussions': 'Discussions',
        'watch_now': 'Watch now',
        'tiktok_for_you': 'For You',
        'like_button': 'Like',
        'unlike_button': 'Unlike',
        'favorite_button': 'Favorite',
        'unfavorite_button': 'Unfavorite',
        'repost_button': 'Repost',
        'subscribe_button': 'Subscribe',
        'subscribed_button': 'Subscribed',
        'comment_button': 'Comment',
        'comment_placeholder': 'Add a comment...',
        'login_note': 'Use your Gmail to get full access to Sattsapp.'
    },
    'kr': {
        'title': 'Satsapp / Saeseob',
        'nav_home': '홈',
        'nav_feed': '피드',
        'nav_reels': '릴스',
        'nav_tiktok': '틱톡',
        'nav_seollangji': 'Seollangji',
        'nav_discussions': '토론',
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
        'no_tiktok_videos': '아직 TikTok 비디오가 없습니다. 곧 다시 확인하세요.',
        'tiktok_title': 'TikTok',
        'tiktok_subtitle': '크리에이터의 인기 짧은 동영상을 시청하세요.',
        'watch_now': '지금 보기',
        'tiktok_for_you': 'For You',
        'like_button': '좋아요',
        'unlike_button': '좋아요 취소',
        'favorite_button': '즐겨찾기',
        'unfavorite_button': '즐겨찾기 제거',
        'repost_button': '리포스트',
        'subscribe_button': '구독',
        'subscribed_button': '구독됨',
        'comment_button': '댓글',
        'comment_placeholder': '댓글 추가...',
        'login_note': '전체 Sattsapp 접근을 위해 Gmail을 사용하세요.',
        'seollangji_title': 'Seollangji 채팅',
        'seollangji_subtitle': 'Sattsapp의 고양이 어시스턴트와 이야기하세요.',
        'seollangji_hint': '동영상 아이디어, 창의적인 팁 또는 인사를 요청하세요.',
        'seollangji_prompt': 'Seollangji에게 보낼 메시지를 입력하세요...',
        'seollangji_welcome': '나에게 말을 걸면 재미있는 콘텐츠 팁으로 답해드릴게요.',
        'discussions_title': '커뮤니티 토론',
        'discussions_subtitle': '모두가 들어와 말하고, 좋아요하고, 댓글을 달 수 있는 공간입니다.',
        'discussions_prompt': '여기에 생각이나 불만을 공유하세요...',
        'discussions_welcome': '대화에 참여하고 모두와 함께 이야기를 나눠보세요!'
    },
    'zh': {
        'title': 'Satsapp / Saeseob',
        'nav_home': '首页',
        'nav_feed': '动态',
        'nav_reels': 'Reels',
        'nav_tiktok': 'TikTok',
        'nav_seollangji': 'Seollangji',
        'nav_discussions': '讨论',
        'nav_sites': '网站',
        'nav_search': '搜索',
        'nav_logout': '登出',
        'seollangji_title': 'Seollangji 聊天',
        'seollangji_subtitle': '与 Sattsapp 的猫助手聊天。',
        'seollangji_hint': '询问视频点子、创意提示或打招呼。',
        'seollangji_prompt': '输入给 Seollangji 的消息...',
        'seollangji_welcome': '跟我说话，我会用有趣的内容建议来回答你。',
        'discussions_title': '社区讨论',
        'discussions_subtitle': '进入房间，与大家一起发言、吐槽和互动。',
        'discussions_prompt': '在这里分享你的观点、抱怨或反应...',
        'discussions_welcome': '加入对话，一起参与社区热聊！',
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
        'no_tiktok_videos': '还没有 TikTok 视频。请稍后再来。',
        'tiktok_title': 'TikTok',
        'tiktok_subtitle': '观看创作者的热门短视频。',
        'watch_now': '立即查看',
        'tiktok_for_you': 'For You',
        'like_button': '点赞',
        'unlike_button': '取消点赞',
        'favorite_button': '收藏',
        'unfavorite_button': '取消收藏',
        'repost_button': '转发',
        'subscribe_button': '订阅',
        'subscribed_button': '已订阅',
        'comment_button': '评论',
        'comment_placeholder': '添加评论...',
        'login_note': '使用 Gmail 以完全访问 Sattsapp。',
        'seollangji_title': 'Seollangji 聊天',
        'seollangji_subtitle': '与 Sattsapp 的猫助手聊天。',
        'seollangji_hint': '询问视频点子、创意提示或打招呼。',
        'seollangji_prompt': '输入给 Seollangji 的消息...',
        'seollangji_welcome': '跟我说话，我会用有趣的内容建议来回答你。',
    },
    'ja': {
        'title': 'Satsapp / Saeseob',
        'nav_home': 'ホーム',
        'nav_feed': 'フィード',
        'nav_reels': 'リール',
        'nav_tiktok': 'TikTok',
        'nav_seollangji': 'Seollangji',
        'nav_discussions': 'ディスカッション',
        'nav_sites': 'サイト',
        'nav_search': '検索',
        'nav_logout': 'ログアウト',
        'seollangji_title': 'Seollangji チャット',
        'seollangji_subtitle': 'Sattsapp の猫アシスタントとチャットしましょう。',
        'seollangji_hint': 'ビデオのアイデア、クリエイティブなヒント、または挨拶を聞いてみてください。',
        'seollangji_prompt': 'Seollangji へのメッセージを入力してください...',
        'seollangji_welcome': '話しかけてくれれば、楽しいコンテンツのヒントでお返事します。',
        'discussions_title': 'コミュニティディスカッション',
        'discussions_subtitle': 'みんなで話したり、愚痴ったり、反応したりできる部屋です。',
        'discussions_prompt': 'ここに意見や愚痴、反応を共有してください...',
        'discussions_welcome': '会話に参加して、コミュニティの盛り上がりに加わりましょう！',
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
        'no_tiktok_videos': 'まだ TikTok 動画がありません。しばらくしてからご確認ください。',
        'tiktok_title': 'TikTok',
        'tiktok_subtitle': 'クリエイターの人気の短い動画を視聴しましょう。',
        'watch_now': '今すぐ見る',
        'tiktok_for_you': 'For You',
        'like_button': 'いいね',
        'unlike_button': 'いいねを取消',
        'favorite_button': 'お気に入り',
        'unfavorite_button': 'お気に入り解除',
        'repost_button': 'リポスト',
        'subscribe_button': 'フォロー',
        'subscribed_button': 'フォロー中',
        'comment_button': 'コメント',
        'comment_placeholder': 'コメントを追加...',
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
    CREATE TABLE IF NOT EXISTS likes(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, post_id INTEGER, UNIQUE(user_id, post_id));
    CREATE TABLE IF NOT EXISTS favorites(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, post_id INTEGER, UNIQUE(user_id, post_id));
    CREATE TABLE IF NOT EXISTS reposts(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, post_id INTEGER, UNIQUE(user_id, post_id));
    CREATE TABLE IF NOT EXISTS subscriptions(id INTEGER PRIMARY KEY AUTOINCREMENT, subscriber_id INTEGER, subscribed_to INTEGER, UNIQUE(subscriber_id, subscribed_to));
    CREATE TABLE IF NOT EXISTS comments(id INTEGER PRIMARY KEY AUTOINCREMENT, post_id INTEGER, user_id INTEGER, content TEXT, created_at INTEGER);
    CREATE TABLE IF NOT EXISTS tiktok_videos(id INTEGER PRIMARY KEY AUTOINCREMENT, title TEXT, author TEXT, video_url TEXT, thumbnail_url TEXT, created_at INTEGER);
    CREATE TABLE IF NOT EXISTS tiktok_likes(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, video_id INTEGER, UNIQUE(user_id, video_id));
    CREATE TABLE IF NOT EXISTS discussion_posts(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, content TEXT, created_at INTEGER);
    CREATE TABLE IF NOT EXISTS discussion_likes(id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, discussion_id INTEGER, UNIQUE(user_id, discussion_id));
    CREATE TABLE IF NOT EXISTS discussion_comments(id INTEGER PRIMARY KEY AUTOINCREMENT, discussion_id INTEGER, user_id INTEGER, content TEXT, created_at INTEGER);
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


def get_post_engagement(db, post_id, current_user_id=None):
    def row_count(query, params):
        return db.execute(query, params).fetchone()[0]

    engagement = {
        'like_count': row_count('SELECT COUNT(*) FROM likes WHERE post_id=?', (post_id,)),
        'favorite_count': row_count('SELECT COUNT(*) FROM favorites WHERE post_id=?', (post_id,)),
        'repost_count': row_count('SELECT COUNT(*) FROM reposts WHERE post_id=?', (post_id,)),
        'comment_count': row_count('SELECT COUNT(*) FROM comments WHERE post_id=?', (post_id,)),
        'liked': False,
        'favorited': False,
        'reposted': False,
        'subscribed': False,
        'comments': []
    }

    if current_user_id:
        engagement['liked'] = db.execute('SELECT 1 FROM likes WHERE post_id=? AND user_id=?', (post_id, current_user_id)).fetchone() is not None
        engagement['favorited'] = db.execute('SELECT 1 FROM favorites WHERE post_id=? AND user_id=?', (post_id, current_user_id)).fetchone() is not None
        engagement['reposted'] = db.execute('SELECT 1 FROM reposts WHERE post_id=? AND user_id=?', (post_id, current_user_id)).fetchone() is not None

    comments = db.execute('SELECT c.content, c.created_at, u.name as user_name FROM comments c JOIN users u ON u.id=c.user_id WHERE c.post_id=? ORDER BY c.created_at DESC LIMIT 3', (post_id,)).fetchall()
    engagement['comments'] = [
        {'content': c['content'], 'created_at': time.strftime('%Y-%m-%d %H:%M', time.localtime(c['created_at'])), 'user_name': c['user_name']}
        for c in comments
    ]

    return engagement


def get_discussion_engagement(db, discussion_id, current_user_id=None):
    like_count = db.execute('SELECT COUNT(*) FROM discussion_likes WHERE discussion_id=?', (discussion_id,)).fetchone()[0]
    comment_count = db.execute('SELECT COUNT(*) FROM discussion_comments WHERE discussion_id=?', (discussion_id,)).fetchone()[0]
    liked = False
    if current_user_id:
        liked = db.execute('SELECT 1 FROM discussion_likes WHERE discussion_id=? AND user_id=?', (discussion_id, current_user_id)).fetchone() is not None
    return {'like_count': like_count, 'comment_count': comment_count, 'liked': liked}


def get_tiktok_like_status(db, video_id, user_id=None):
    like_count = db.execute('SELECT COUNT(*) FROM tiktok_likes WHERE video_id=?', (video_id,)).fetchone()[0]
    liked = False
    if user_id:
        liked = db.execute('SELECT 1 FROM tiktok_likes WHERE video_id=? AND user_id=?', (video_id, user_id)).fetchone() is not None
    return like_count, liked


def ensure_tiktok_videos(db):
    count = db.execute('SELECT COUNT(*) FROM tiktok_videos').fetchone()[0]
    if count == 0:
        sample_videos = [
            {'title': 'Magic Mirror Dance', 'author': '@trendycat', 'video_url': 'https://www.tiktok.com/@trendycat/video/7000000000000000000', 'thumbnail_url': 'https://via.placeholder.com/480x320.png?text=TikTok+1'},
            {'title': 'City Lights Remix', 'author': '@nightvibes', 'video_url': 'https://www.tiktok.com/@nightvibes/video/7000000000000000001', 'thumbnail_url': 'https://via.placeholder.com/480x320.png?text=TikTok+2'},
            {'title': 'Cute Pets Compilation', 'author': '@furrymoments', 'video_url': 'https://www.tiktok.com/@furrymoments/video/7000000000000000002', 'thumbnail_url': 'https://via.placeholder.com/480x320.png?text=TikTok+3'},
            {'title': 'Glow City Vibes', 'author': '@citychoreo', 'video_url': 'https://www.tiktok.com/@citychoreo/video/7000000000000000003', 'thumbnail_url': 'https://via.placeholder.com/480x320.png?text=TikTok+4'},
            {'title': 'Retro Remix Challenge', 'author': '@retroflow', 'video_url': 'https://www.tiktok.com/@retroflow/video/7000000000000000004', 'thumbnail_url': 'https://via.placeholder.com/480x320.png?text=TikTok+5'},
            {'title': 'Latte Art Loop', 'author': '@coffeemuse', 'video_url': 'https://www.tiktok.com/@coffeemuse/video/7000000000000000005', 'thumbnail_url': 'https://via.placeholder.com/480x320.png?text=TikTok+6'},
            {'title': 'Neon Street Beats', 'author': '@neondance', 'video_url': 'https://www.tiktok.com/@neondance/video/7000000000000000006', 'thumbnail_url': 'https://via.placeholder.com/480x320.png?text=TikTok+7'},
            {'title': 'Dreamy Chill Loop', 'author': '@cloudvibes', 'video_url': 'https://www.tiktok.com/@cloudvibes/video/7000000000000000007', 'thumbnail_url': 'https://via.placeholder.com/480x320.png?text=TikTok+8'}
        ]
        cur = db.cursor()
        for video in sample_videos:
            cur.execute('INSERT INTO tiktok_videos(title, author, video_url, thumbnail_url, created_at) VALUES (?,?,?,?,?)',
                        (video['title'], video['author'], video['video_url'], video['thumbnail_url'], int(time.time())))
        db.commit()


def get_tiktok_embed_src(video_url):
    try:
        parsed = urlparse(video_url)
        path = parsed.path.strip('/')
        parts = path.split('/')
        if 'video' in parts:
            idx = parts.index('video')
            if idx + 1 < len(parts):
                return f'https://www.tiktok.com/embed/v2/{parts[idx+1]}'
    except Exception:
        pass
    return None


def generate_seollangji_reply(user_name, content):
    text = (content or '').strip()
    if not text:
        return 'Meow! Diga algo para começar a nossa conversa.'
    lower = text.lower()
    responses = []
    greetings = ['oi', 'olá', 'hello', 'hi', 'hey', '안녕', 'こんにちは', '你好']
    if any(g in lower for g in greetings):
        responses.append(f'Olá {user_name}! Sou a Seollangji, sua ajudante felina com energia inteligente. 😺')
    if any(word in lower for word in ['tiktok', 'reel', 'vídeo', 'video', 'viral', 'trend', 'vídeo', 'tiktok']):
        responses.append('Quer ver os TikToks mais quentes? Eu trouxe os melhores vídeos direto para a nossa tela.')
    if any(word in lower for word in ['curtir', 'like', 'favorito', 'favorite', '좋아요', 'gostar']):
        responses.append('Adoro quando você interage com os posts e os vídeos. Continue curtindo e comentando!')
    if any(word in lower for word in ['ajuda', 'help', '도와줘', '助けて', '帮助', 'preciso']):
        responses.append('Estou aqui para ajudar: posso sugerir vídeos, ideias virais ou uma boa conversa.')
    if any(word in lower for word in ['xing', 'xingar', 'raiva', 'brigas', 'mimimi', 'fodase']):
        responses.append('Relaxa, respira fundo. Pode desabafar aqui, mas mantenha a vibe da comunidade segura.')
    if not responses:
        choices = [
            'Seollangji aqui! Me conta mais e eu te ajudo com o conteúdo mais legal.',
            'Legal! Quero saber mais sobre o que você curte para sugerir o melhor conteúdo.',
            'Vou buscar algo criativo pra você: fala um pouco do que está sentindo.'
        ]
        return random.choice(choices)
    return ' '.join(responses)


def format_post(db, p, current_user_id=None):
    post_id = p['id']
    current_user_id = current_user_id or None
    like_count = db.execute('SELECT COUNT(*) FROM likes WHERE post_id=?', (post_id,)).fetchone()[0]
    favorite_count = db.execute('SELECT COUNT(*) FROM favorites WHERE post_id=?', (post_id,)).fetchone()[0]
    repost_count = db.execute('SELECT COUNT(*) FROM reposts WHERE post_id=?', (post_id,)).fetchone()[0]
    comment_count = db.execute('SELECT COUNT(*) FROM comments WHERE post_id=?', (post_id,)).fetchone()[0]
    liked = False
    favorited = False
    reposted = False
    subscribed = False
    if current_user_id:
        liked = db.execute('SELECT 1 FROM likes WHERE post_id=? AND user_id=?', (post_id, current_user_id)).fetchone() is not None
        favorited = db.execute('SELECT 1 FROM favorites WHERE post_id=? AND user_id=?', (post_id, current_user_id)).fetchone() is not None
        reposted = db.execute('SELECT 1 FROM reposts WHERE post_id=? AND user_id=?', (post_id, current_user_id)).fetchone() is not None
        subscribed = db.execute('SELECT 1 FROM subscriptions WHERE subscriber_id=? AND subscribed_to=?', (current_user_id, p['user_id'])).fetchone() is not None
    comments = db.execute('SELECT c.content, c.created_at, u.name as user_name FROM comments c JOIN users u ON u.id=c.user_id WHERE c.post_id=? ORDER BY c.created_at DESC LIMIT 3', (post_id,)).fetchall()
    return {
        'id': p['id'],
        'user_id': p['user_id'],
        'name': p['name'],
        'text': p['text'] or '',
        'media_url': p['media_url'],
        'youtube_id': p['youtube_id'],
        'created_at': time.strftime('%Y-%m-%d %H:%M', time.localtime(p['created_at'])),
        'like_count': like_count,
        'favorite_count': favorite_count,
        'repost_count': repost_count,
        'comment_count': comment_count,
        'liked': liked,
        'favorited': favorited,
        'reposted': reposted,
        'subscribed': subscribed,
        'comments': [
            {'content': c['content'], 'created_at': time.strftime('%Y-%m-%d %H:%M', time.localtime(c['created_at'])), 'user_name': c['user_name']}
            for c in comments
        ]
    }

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
.grid{display:grid;gap:18px;grid-template-columns:repeat(auto-fit,minmax(160px,1fr))}
small{color:var(--muted)}
@media(max-width:980px){main{grid-template-columns:1fr}}
</style>
</head><body>
<header><div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap"><div><strong>🐾 Sattsapp (Saeseob)</strong> — {{ t['feed_title'] }} / {{ t['reels_title'] }}</div><nav>
<a href="/?lang={{ lang }}">{{ t['nav_home'] }}</a>
<a href="/feed?lang={{ lang }}">{{ t['nav_feed'] }}</a>
<a href="/reels?lang={{ lang }}">{{ t['nav_reels'] }}</a>
<a href="/tiktok?lang={{ lang }}">{{ t['nav_tiktok'] }}</a>
<a href="/seollangji?lang={{ lang }}">{{ t['nav_seollangji'] }}</a>
<a href="/discussions?lang={{ lang }}">{{ t['nav_discussions'] }}</a>
<a href="/sites?lang={{ lang }}">{{ t['nav_sites'] }}</a>
<a href="/search?lang={{ lang }}">{{ t['nav_search'] }}</a>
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
                <div style="margin-top:12px;font-size:0.95rem;color:var(--muted)">❤️ {{p['like_count']}} ▪ ⭐ {{p['favorite_count']}} ▪ 🔁 {{p['repost_count']}} ▪ 💬 {{p['comment_count']}}</div>
                {% if user %}
                    <div style="margin-top:12px;display:flex;flex-wrap:wrap;gap:10px">
                        <form action="/like/{{p['id']}}?lang={{lang}}" method="post" style="display:inline"><button type="submit">{{ t['unlike_button'] if p['liked'] else t['like_button'] }}</button></form>
                        <form action="/favorite/{{p['id']}}?lang={{lang}}" method="post" style="display:inline"><button type="submit">{{ t['unfavorite_button'] if p['favorited'] else t['favorite_button'] }}</button></form>
                        <form action="/repost/{{p['id']}}?lang={{lang}}" method="post" style="display:inline"><button type="submit">{{ t['repost_button'] }}</button></form>
                        {% if p['user_id'] != user['id'] %}
                            <form action="/subscribe/{{p['user_id']}}?lang={{lang}}" method="post" style="display:inline"><button type="submit">{{ t['subscribed_button'] if p['subscribed'] else t['subscribe_button'] }}</button></form>
                        {% endif %}
                    </div>
                    <form action="/comment/{{p['id']}}?lang={{lang}}" method="post" style="margin-top:12px">
                        <input name="content" placeholder="{{ t['comment_placeholder'] }}" required>
                        <button type="submit">{{ t['comment_button'] }}</button>
                    </form>
                {% endif %}
                {% if p['comments'] %}
                    <div style="margin-top:14px;padding:14px;background:#faf2ff;border-radius:16px">
                        {% for c in p['comments'] %}
                            <div style="margin-bottom:10px"><strong>{{ c['user_name'] }}</strong> <small>{{ c['created_at'] }}</small><div>{{ c['content'] }}</div></div>
                        {% endfor %}
                    </div>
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
                    <div style="margin-top:12px;font-size:0.95rem;color:var(--muted)">❤️ {{p['like_count']}} ▪ ⭐ {{p['favorite_count']}} ▪ 🔁 {{p['repost_count']}} ▪ 💬 {{p['comment_count']}}</div>
                    {% if user %}
                        <div style="margin-top:12px;display:flex;flex-wrap:wrap;gap:10px">
                            <form action="/like/{{p['id']}}?lang={{lang}}" method="post" style="display:inline"><button type="submit">{{ t['unlike_button'] if p['liked'] else t['like_button'] }}</button></form>
                            <form action="/favorite/{{p['id']}}?lang={{lang}}" method="post" style="display:inline"><button type="submit">{{ t['unfavorite_button'] if p['favorited'] else t['favorite_button'] }}</button></form>
                            <form action="/repost/{{p['id']}}?lang={{lang}}" method="post" style="display:inline"><button type="submit">{{ t['repost_button'] }}</button></form>
                            {% if p['user_id'] != user['id'] %}
                                <form action="/subscribe/{{p['user_id']}}?lang={{lang}}" method="post" style="display:inline"><button type="submit">{{ t['subscribed_button'] if p['subscribed'] else t['subscribe_button'] }}</button></form>
                            {% endif %}
                        </div>
                        <form action="/comment/{{p['id']}}?lang={{lang}}" method="post" style="margin-top:12px">
                            <input name="content" placeholder="{{ t['comment_placeholder'] }}" required>
                            <button type="submit">{{ t['comment_button'] }}</button>
                        </form>
                    {% endif %}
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
        <h3 style="margin-top:18px">{{ t['tiktok_for_you'] }}</h3>
    </div>
    <div class="grid">
        {% if videos %}
            {% for v in videos %}
                <div class="site-card">
                    {% if v['embed_src'] %}
                        <div style="margin-bottom:16px"><iframe width="100%" height="360" src="{{ v['embed_src'] }}" frameborder="0" allow="autoplay; fullscreen" allowfullscreen></iframe></div>
                    {% else %}
                        <a href="{{ v['video_url'] }}" target="_blank"><img src="{{ v['thumbnail_url'] }}" alt="{{ v['title'] }}" style="width:100%;border-radius:16px;margin-bottom:12px"></a>
                    {% endif %}
                    <strong>{{ v['title'] }}</strong>
                    <div>{{ v['author'] }}</div>
                    <small>{{ v['created_at'] }}</small>
                    <div style="margin-top:12px;color:var(--muted)">❤️ {{ v['like_count'] }}</div>
                    {% if user_id %}
                        <form action="/tiktok/like/{{ v['id'] }}?lang={{ lang }}" method="post" style="margin-top:12px">
                            <button type="submit">{{ t['unlike_button'] if v['liked'] else t['like_button'] }}</button>
                        </form>
                    {% endif %}
                    <div style="margin-top:12px;color:var(--primary);font-weight:700">{{ t['watch_now'] }}</div>
                </div>
            {% endfor %}
        {% else %}
            <div class="card">{{ t['no_tiktok_videos'] }}</div>
        {% endif %}
    </div>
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

DISCUSSIONS_BODY = '''
<div class="left">
    <a href="/?lang={{ lang }}">{{ t['back'] }}</a>
    <div class="page-card">
        <h3>{{ t['discussions_title'] }}</h3>
        <p>{{ t['discussions_subtitle'] }}</p>
    </div>
</div>
<div class="center">
    <div class="page-card">
        <h2>{{ t['discussions_title'] }}</h2>
        <p>{{ t['discussions_welcome'] }}</p>
    </div>
    {% if user %}
        <div class="card">
            <form action="/discussions/post?lang={{ lang }}" method="post">
                <textarea name="content" rows="4" placeholder="{{ t['discussions_prompt'] }}"></textarea>
                <button type="submit">{{ t['post_button'] }}</button>
            </form>
        </div>
    {% else %}
        <div class="card">
            <p>{{ t['guest_intro'] }}</p>
            <p><a href="/login?lang={{ lang }}">{{ t['login_account'] }}</a></p>
        </div>
    {% endif %}
    {% if posts %}
        {% for post in posts %}
            <div class="card">
                <div><strong>{{ post['name'] }}</strong> <small>{{ post['created_at'] }}</small></div>
                <p>{{ post['content'] }}</p>
                <div style="margin-top:12px;color:var(--muted)">❤️ {{ post['like_count'] }} ▪ 💬 {{ post['comment_count'] }}</div>
                {% if user %}
                    <form action="/discussions/like/{{ post['id'] }}?lang={{ lang }}" method="post" style="display:inline-block;margin-top:12px">
                        <button type="submit">{{ t['unlike_button'] if post['liked'] else t['like_button'] }}</button>
                    </form>
                    <form action="/discussions/comment/{{ post['id'] }}?lang={{ lang }}" method="post" style="margin-top:12px">
                        <input name="content" placeholder="{{ t['comment_placeholder'] }}" required>
                        <button type="submit">{{ t['comment_button'] }}</button>
                    </form>
                {% endif %}
            </div>
        {% endfor %}
    {% else %}
        <div class="card">{{ t['discussions_welcome'] }}</div>
    {% endif %}
</div>
<div class="right">
    <div class="card">
        <h4>{{ t['discussions_title'] }}</h4>
        <p>{{ t['discussions_subtitle'] }}</p>
    </div>
</div>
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
    user_id = session.get('user_id')
    posts = db.execute('SELECT p.*, u.name FROM posts p LEFT JOIN users u ON u.id=p.user_id ORDER BY p.created_at DESC').fetchall()
    posts = [format_post(db, p, user_id) for p in posts]
    user = db.execute('SELECT * FROM users WHERE id=?', (user_id,)).fetchone() if user_id else None
    body = render_template_string(FEED_BODY, posts=posts, t=text, lang=lang, user=user)
    return render_page(body)

@app.route('/reels')
def reels():
    lang = get_lang()
    text = TEXTS.get(lang, TEXTS['pt'])
    db = get_db()
    user_id = session.get('user_id')
    posts = db.execute('SELECT p.*, u.name FROM posts p LEFT JOIN users u ON u.id=p.user_id WHERE (p.youtube_id IS NOT NULL AND p.youtube_id != "") OR (p.media_url IS NOT NULL AND p.media_url != "") ORDER BY p.created_at DESC').fetchall()
    reels = [format_post(db, p, user_id) for p in posts]
    user = db.execute('SELECT * FROM users WHERE id=?', (user_id,)).fetchone() if user_id else None
    body = render_template_string(REELS_BODY, reels=reels, t=text, lang=lang, user=user)
    return render_page(body)

@app.route('/tiktok')
def tiktok_page():
    lang = get_lang()
    text = TEXTS.get(lang, TEXTS['pt'])
    db = get_db()
    user_id = session.get('user_id')
    ensure_tiktok_videos(db)
    videos = db.execute('SELECT * FROM tiktok_videos ORDER BY RANDOM() LIMIT 5').fetchall()
    videos = [
        dict(
            id=v['id'],
            title=v['title'],
            author=v['author'],
            video_url=v['video_url'],
            thumbnail_url=v['thumbnail_url'],
            created_at=time.strftime('%Y-%m-%d', time.localtime(v['created_at'])),
            embed_src=get_tiktok_embed_src(v['video_url']),
            like_count=db.execute('SELECT COUNT(*) FROM tiktok_likes WHERE video_id=?', (v['id'],)).fetchone()[0],
            liked=db.execute('SELECT 1 FROM tiktok_likes WHERE video_id=? AND user_id=?', (v['id'], user_id)).fetchone() is not None if user_id else False
        )
        for v in videos
    ]
    body = render_template_string(TIKTOK_BODY, videos=videos, t=text, lang=lang, user_id=user_id)
    return render_page(body)

@app.route('/tiktok/like/<int:video_id>', methods=['POST'])
def tiktok_like(video_id):
    if 'user_id' not in session:
        return redirect(url_for('index', lang=get_lang()))
    db = get_db()
    user_id = session['user_id']
    exists = db.execute('SELECT 1 FROM tiktok_likes WHERE video_id=? AND user_id=?', (video_id, user_id)).fetchone()
    cur = db.cursor()
    if exists:
        cur.execute('DELETE FROM tiktok_likes WHERE video_id=? AND user_id=?', (video_id, user_id))
    else:
        cur.execute('INSERT OR IGNORE INTO tiktok_likes(user_id,video_id) VALUES (?,?)', (user_id, video_id))
    db.commit()
    return redirect(url_for('tiktok_page', lang=get_lang()))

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
        return redirect(url_for('index', lang=get_lang()))
    db = get_db()
    user = db.execute('SELECT * FROM users WHERE id=?', (session['user_id'],)).fetchone()
    user_name = user['name'] if user else 'amigo'
    content = request.form.get('content', '').strip()
    reply = generate_seollangji_reply(user_name, content)
    messages = session.get('seollangji_messages', [])
    if content:
        messages.append({'sender': 'You', 'content': content, 'created_at': time.strftime('%Y-%m-%d %H:%M')})
    else:
        messages.append({'sender': 'You', 'content': '(mensagem vazia)', 'created_at': time.strftime('%Y-%m-%d %H:%M')})
    messages.append({'sender': 'Seollangji', 'content': reply, 'created_at': time.strftime('%Y-%m-%d %H:%M')})
    session['seollangji_messages'] = messages
    return redirect(url_for('seollangji_page', lang=get_lang()))

@app.route('/discussions')
def discussions_page():
    lang = get_lang()
    text = TEXTS.get(lang, TEXTS['pt'])
    db = get_db()
    user_id = session.get('user_id')
    posts = db.execute('SELECT p.*, u.name FROM discussion_posts p LEFT JOIN users u ON u.id=p.user_id ORDER BY p.created_at DESC').fetchall()
    discussion_posts = []
    for p in posts:
        engagement = get_discussion_engagement(db, p['id'], user_id)
        discussion_posts.append({
            'id': p['id'],
            'user_id': p['user_id'],
            'name': p['name'] or 'Anônimo',
            'content': p['content'],
            'created_at': time.strftime('%Y-%m-%d %H:%M', time.localtime(p['created_at'])),
            'like_count': engagement['like_count'],
            'comment_count': engagement['comment_count'],
            'liked': engagement['liked']
        })
    user = db.execute('SELECT * FROM users WHERE id=?', (user_id,)).fetchone() if user_id else None
    body = render_template_string(DISCUSSIONS_BODY, posts=discussion_posts, t=text, lang=lang, user=user)
    return render_page(body)

@app.route('/discussions/post', methods=['POST'])
def discussions_post():
    if 'user_id' not in session:
        return redirect(url_for('index', lang=get_lang()))
    content = request.form.get('content', '').strip()
    if content:
        db = get_db()
        cur = db.cursor()
        cur.execute('INSERT INTO discussion_posts(user_id,content,created_at) VALUES (?,?,?)', (session['user_id'], content[:800], int(time.time())))
        db.commit()
    return redirect(url_for('discussions_page', lang=get_lang()))

@app.route('/discussions/like/<int:discussion_id>', methods=['POST'])
def discussions_like(discussion_id):
    if 'user_id' not in session:
        return redirect(url_for('index', lang=get_lang()))
    db = get_db()
    user_id = session['user_id']
    exists = db.execute('SELECT 1 FROM discussion_likes WHERE discussion_id=? AND user_id=?', (discussion_id, user_id)).fetchone()
    cur = db.cursor()
    if exists:
        cur.execute('DELETE FROM discussion_likes WHERE discussion_id=? AND user_id=?', (discussion_id, user_id))
    else:
        cur.execute('INSERT OR IGNORE INTO discussion_likes(user_id,discussion_id) VALUES (?,?)', (user_id, discussion_id))
    db.commit()
    return redirect(url_for('discussions_page', lang=get_lang()))

@app.route('/discussions/comment/<int:discussion_id>', methods=['POST'])
def discussions_comment(discussion_id):
    if 'user_id' not in session:
        return redirect(url_for('index', lang=get_lang()))
    content = request.form.get('content', '').strip()
    if content:
        db = get_db()
        cur = db.cursor()
        cur.execute('INSERT INTO discussion_comments(discussion_id,user_id,content,created_at) VALUES (?,?,?,?)', (discussion_id, session['user_id'], content[:500], int(time.time())))
        db.commit()
    return redirect(url_for('discussions_page', lang=get_lang()))

@app.route('/like/<int:post_id>', methods=['POST'])
def like_post(post_id):
    if 'user_id' not in session:
        return redirect(url_for('index', lang=get_lang()))
    user_id = session['user_id']
    db = get_db()
    exists = db.execute('SELECT 1 FROM likes WHERE post_id=? AND user_id=?', (post_id, user_id)).fetchone()
    cur = db.cursor()
    if exists:
        cur.execute('DELETE FROM likes WHERE post_id=? AND user_id=?', (post_id, user_id))
    else:
        cur.execute('INSERT OR IGNORE INTO likes(user_id,post_id) VALUES (?,?)', (user_id, post_id))
    db.commit()
    return redirect(url_for('reels', lang=get_lang()))

@app.route('/favorite/<int:post_id>', methods=['POST'])
def favorite_post(post_id):
    if 'user_id' not in session:
        return redirect(url_for('index', lang=get_lang()))
    user_id = session['user_id']
    db = get_db()
    exists = db.execute('SELECT 1 FROM favorites WHERE post_id=? AND user_id=?', (post_id, user_id)).fetchone()
    cur = db.cursor()
    if exists:
        cur.execute('DELETE FROM favorites WHERE post_id=? AND user_id=?', (post_id, user_id))
    else:
        cur.execute('INSERT OR IGNORE INTO favorites(user_id,post_id) VALUES (?,?)', (user_id, post_id))
    db.commit()
    return redirect(url_for('reels', lang=get_lang()))

@app.route('/repost/<int:post_id>', methods=['POST'])
def repost_post(post_id):
    if 'user_id' not in session:
        return redirect(url_for('index', lang=get_lang()))
    user_id = session['user_id']
    db = get_db()
    cur = db.cursor()
    cur.execute('INSERT OR IGNORE INTO reposts(user_id,post_id) VALUES (?,?)', (user_id, post_id))
    db.commit()
    return redirect(url_for('reels', lang=get_lang()))

@app.route('/subscribe/<int:target_user_id>', methods=['POST'])
def subscribe_user(target_user_id):
    if 'user_id' not in session:
        return redirect(url_for('index', lang=get_lang()))
    user_id = session['user_id']
    if user_id == target_user_id:
        return redirect(url_for('reels', lang=get_lang()))
    db = get_db()
    exists = db.execute('SELECT 1 FROM subscriptions WHERE subscriber_id=? AND subscribed_to=?', (user_id, target_user_id)).fetchone()
    cur = db.cursor()
    if exists:
        cur.execute('DELETE FROM subscriptions WHERE subscriber_id=? AND subscribed_to=?', (user_id, target_user_id))
    else:
        cur.execute('INSERT OR IGNORE INTO subscriptions(subscriber_id,subscribed_to) VALUES (?,?)', (user_id, target_user_id))
    db.commit()
    return redirect(url_for('reels', lang=get_lang()))

@app.route('/comment/<int:post_id>', methods=['POST'])
def comment_post(post_id):
    if 'user_id' not in session:
        return redirect(url_for('index', lang=get_lang()))
    content = request.form.get('content', '').strip()
    if content:
        db = get_db()
        cur = db.cursor()
        cur.execute('INSERT INTO comments(post_id,user_id,content,created_at) VALUES (?,?,?,?)', (post_id, session['user_id'], content, int(time.time())))
        db.commit()
    return redirect(url_for('reels', lang=get_lang()))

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

if __name__ == '__main__':
    with app.app_context():
        init_db()
    app.run(debug=True, port=5000)
