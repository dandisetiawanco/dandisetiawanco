"""Conceptual application boundary and hand-drawn engineering symbols."""
from theme_tokens import svg, text, gradient


def architecture(c, small):
    width = 520 if small else 870
    mid = width//2
    gap = 129 if small else 205
    left, right = mid-gap, mid+gap
    branch = 114 if small else 98
    join = branch + (143 if small else 116)
    end = join + (112 if small else 94)
    body = gradient("facet", "FFFFFF BDECEB 6EB9FF 0866FF 003FAD")
    body += gradient("window", f"{c.ground[1:]} {c.pool[1:]} {c.ground[1:]}", 'x2="1" y2="0"')

    def label(x,y,value,size=21,strong=False):
        return text(x,y,size,value,c.accent if strong else c.ink,
                    600 if strong else 400,-.4,anchor="middle")

    body += label(mid,25,"Web, mobile and desktop clients",24,True)
    body += f'<rect x="6" y="42" width="{width-12}" height="40" rx="8" fill="url(#window)" opacity=".82"/>'
    body += label(mid,69,"APIs · Authentication · Business logic · Events" if small else
                  "APIs · Authentication · Business logic · Real-time events",20 if small else 22)
    body += f'''<g fill="none" stroke="{c.accent}" stroke-width="2">
<path d="M{mid} 31V42M{mid} 82V{branch}M{left} {branch+13}V{branch+8}q0-8 8-8H{right-8}q8 0 8 8v5"/>
<path d="M{left} {join-11}v3q0 8 8 8H{right-8}q8 0 8-8v-3M{mid} {join}v15"/>
<path d="M{mid-37} {branch+65}h74m-66-7-8 7 8 7m58-14 8 7-8 7"/></g>
<path d="M{mid} {branch+51}l14 14-14 14-14-14Z" fill="url(#facet)" stroke="{c.rim}"/>
<path d="M{mid-9} {branch+65}l9 4 9-4" stroke="white" fill="none"/>'''
    for x,title,a,b in [(left,"Software services","Data stores","Integrations"),
                        (right,"AI orchestration","Models · Memory","MCP · Tools")]:
        body += label(x,branch+41,title,22 if small else 25,True)
        body += label(x,branch+70,a,20 if small else 22)
        body += label(x,branch+96,b,20 if small else 22)
    body += label(mid,join+39,"Permissions · Approval · Verification",22,True)
    body += f'<path stroke="{c.grid}" stroke-width="2" d="M20 {join+53}H{width-20}"/>'
    body += label(mid,join+80,"Security · Tests · CI/CD · Observability",21)
    return svg(width,end,"One application, two connected systems",
               "Clients use application services. Data and AI tools share execution controls and engineering foundations.",body)


# Original 32-unit line drawings. Each depicts the corresponding practice.
PRINCIPLES = [
    ("System Architecture","M2 9l14-7 14 7-14 7ZM2 16l14 7 14-7M2 23l14 7 14-7",
     "Separate responsibilities so","services can change independently."),
    ("Agentic Systems","M4 3h9v9H4zM19 20h9v9h-9zM8 12v12h11M13 7h11v8m-5-5 5 5 5-5",
     "Give models context and limit","which tools they can call."),
    ("Security & Reliability","M16 2L4 7v8q0 9 12 15 12-6 12-15V7ZM10 15l4 4 8-9",
     "Limit access to sensitive data","and verify what each action did."),
    ("Engineering Delivery","M7 9v14m0-14a3 3 0 1 1 .1 0M7 23a3 3 0 1 0 .1 0M25 9a3 3 0 1 1 .1 0M25 9q0 10-9 10t-9 4",
     "Review changes in Git, automate","tests and version each release.")
]


def practice(c,small):
    out = gradient("edge","0866FF 3FABF3 0866FF")
    for i,(title,glyph,line1,line2) in enumerate(PRINCIPLES):
        x = 9 if small else 8+438*(i%2)
        y = 10+(i if small else i//2)*114
        out += f'<path transform="translate({x} {y})" d="{glyph}" stroke="url(#edge)" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round" fill="none"/>'
        out += text(x+48,y+24,24,title,c.ink,600,-.65)
        for j,line in enumerate((line1,line2)):
            out += text(x+48,y+54+j*26,21,line,c.ink,400,-.25)
    return svg(438 if small else 880,454 if small else 226,"Engineering in Practice",
               " ".join(f"{t}. {a} {b}" for t,_,a,b in PRINCIPLES),out)
