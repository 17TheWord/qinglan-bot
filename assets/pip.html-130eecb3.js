import{_ as s,M as l,p as d,q as t,R as e,t as n,N as c,V as o,a1 as a}from"./framework-96b046e1.js";const r={},v=e("h1",{id:"使用-uv-或-pip-安装",tabindex:"-1"},[e("a",{class:"header-anchor",href:"#使用-uv-或-pip-安装","aria-hidden":"true"},"#"),n(" 使用 uv 或 pip 安装")],-1),p=a(`<li><p>准备一个空目录存放 Bot 配置与数据，并安装 Python 3.12 及以上版本（推荐 3.14）。</p></li><li><p>创建并激活虚拟环境，然后安装青岚Bot：</p><div class="language-bash line-numbers-mode" data-ext="sh"><pre class="language-bash"><code>python <span class="token parameter variable">-m</span> venv .venv
<span class="token builtin class-name">source</span> .venv/bin/activate
<span class="token comment"># Windows: .venv\\Scripts\\activate</span>
pip <span class="token function">install</span> qinglan-bot
</code></pre><div class="line-numbers" aria-hidden="true"><div class="line-number"></div><div class="line-number"></div><div class="line-number"></div><div class="line-number"></div></div></div><p>使用 uv 也可以：</p><div class="language-bash line-numbers-mode" data-ext="sh"><pre class="language-bash"><code>uv venv
uv pip <span class="token function">install</span> qinglan-bot
</code></pre><div class="line-numbers" aria-hidden="true"><div class="line-number"></div><div class="line-number"></div></div></div></li>`,2),u=a(`<p>在目录中创建 <code>.env</code>，至少配置 NoneBot 驱动、超级用户和数据库：</p><div class="language-dotenv line-numbers-mode" data-ext="dotenv"><pre class="language-dotenv"><code>DRIVER=~fastapi+~httpx+~websockets
HOST=0.0.0.0
PORT=8080
SUPERUSERS=[&quot;你的平台用户ID&quot;]
SQLALCHEMY_DATABASE_URL=sqlite+aiosqlite:///./data/qinglan.db
</code></pre><div class="line-numbers" aria-hidden="true"><div class="line-number"></div><div class="line-number"></div><div class="line-number"></div><div class="line-number"></div><div class="line-number"></div></div></div>`,2),m=a(`<li><p>初始化数据库并启动：</p><div class="language-bash line-numbers-mode" data-ext="sh"><pre class="language-bash"><code>qinglan-bot db upgrade
qinglan-bot db check
qinglan-bot run
</code></pre><div class="line-numbers" aria-hidden="true"><div class="line-number"></div><div class="line-number"></div><div class="line-number"></div></div></div><p>也可以使用 <code>python -m qinglan_cli db upgrade</code> 等模块命令。</p></li><li><p>在已连接的群聊或 QQ 频道中发送 <code>/mc help</code> 查看管理命令。</p></li>`,2);function b(h,_){const i=l("RouterLink");return d(),t("div",null,[v,e("ol",null,[p,e("li",null,[u,e("p",null,[n("然后按 "),c(i,{to:"/install/platforms.html"},{default:o(()=>[n("平台连接配置")]),_:1}),n(" 配置 OneBot V11、QQ 官方或 Minecraft 连接。")])]),m])])}const f=s(r,[["render",b],["__file","pip.html.vue"]]);export{f as default};
