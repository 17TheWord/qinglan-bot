import {defaultTheme} from 'vuepress'
import {searchPlugin} from '@vuepress/plugin-search'

module.exports = {
    title: '青岚',
    description: 'Minecraft 服务器与 QQ 生态消息互通机器人',
    base: '/qinglan-bot/',
    locales: {
        '/': {
            lang: 'zh-CN',
        }
    },
    head: [['link', {rel: 'icon', href: '/qinglan-bot/favicon.jpg'}]],
    plugins: [
        searchPlugin({}),
    ],
    theme: defaultTheme({
        notFound: ["404 Not Found，页面丢失。"],
        backToHome: "<-回到首页",
        repo: '17TheWord/qinglan-bot',
        navbar: [
            {
                text: '首页',
                link: '/',
            },
            {
                text: '安装',
                link: '/install/',
            },
            {
                text: '功能与配置',
                link: '/usage/',
            },
            {
                text: '关于',
                link: '/about.html',
            },
        ],

        //左侧列表
        sidebar: {
            '/install/': [
                '/install/README.md',
                '/install/docker.md',
                '/install/platforms.md',
                '/install/go-cqhttp.md',
                {
                    text: '安装青岚Bot',
                    children: [
                        '/install/qinglanbot/README.md',
                        '/install/qinglanbot/pip.md',
                        '/install/qinglanbot/nonebot.md',
                    ]
                },
                '/install/congrats.md',
            ],
            '/usage/': [
                '/usage/README.md',
                '/usage/settings.md',
            ],
        },
    }),
}
