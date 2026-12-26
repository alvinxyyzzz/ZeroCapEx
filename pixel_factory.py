"""Original low-resolution artwork, playable equipment stations and sprite icons.
The factory image is a symbolic interface, not an engineering schematic."""
from html import escape

def sprite(pattern,x=0,y=0,scale=1,css=''):
    palette={'K':'#171a39','D':'#303894','B':'#515be8','L':'#bfc4ff','W':'#fff3d9','O':'#ff7950','Y':'#ffcf70','T':'#72d9d7'}
    rectangles=[]
    for iy,row in enumerate(pattern):
        ix=0
        while ix<len(row):
            c=row[ix];end=ix+1
            while end<len(row) and row[end]==c:end+=1
            if c in palette:rectangles.append(f'<rect x="{ix}" y="{iy}" width="{end-ix}" height="1" fill="{palette[c]}"/>')
            ix=end
    return f'<g class="{css}" transform="translate({x} {y}) scale({scale})">'+''.join(rectangles)+'</g>'

BOT=[
'......OO......',
'......YY......',
'....KKKKKK....',
'...KWWWWWWK...',
'..KWWWWWWWWK..',
'..KWKWWWKWK...',
'..KWKWWWKWK...',
'..KWWTTWWWK...',
'...KWWWWWWK...',
'....KKKKKK....',
'..KOOOYYOOOK..',
'.KOKOOYYOOKOK.',
'.KKKOOOOOOKKK.',
'...KOOOOOOK...',
'...KKK..KKK...',
'...KDD..DDK...',
'...KKK..KKK...']
ICON_PATTERNS={
'find':['..KKKK..','.KWWWWK.','KWBBBBWK','KWBWWBWK','KWBWWBWK','.KWWWWK.','..KKKKBK','......KK'],
'screen':['.KKKKKK.','KBBBBBBK','KLWLLWBK','KLWOLWBK','KLOYYLBK','KBBBBBBK','.KKKKKK.','..KKKK..'],
'plan':['K.......','KW....OO','KW..OOOK','KW..OKKK','KWWWK..K','KWOKK..K','KWKK...K','KKKKKKKK'],
}
def small_icon(kind):
    return '<svg class="pixel-icon" viewBox="0 0 8 8" aria-hidden="true" shape-rendering="crispEdges">'+sprite(ICON_PATTERNS[kind])+'</svg>'

def panel(pre):
    controls=[]
    for num,slug,name,action,initial,state in [
        ('01','air','Air compressor','Seal the air leak','false','Leaking'),
        ('02','heat','Boiler & steam','Light the boiler','false','Idle'),
        ('03','light','Lighting','Switch on the lights','true','On')]:
        controls.append(f'<button type="button" class="pixel-station-link" data-station="{slug}" aria-label="{escape(name)}: {action}" aria-pressed="{initial}" aria-controls="factory-floor"><span class="station-number" aria-hidden="true">{num}</span><span class="station-name">{escape(name)}</span><span class="station-state" aria-hidden="true">{state}</span></button>')
    return '''<figure class="hero-instrument pixel-console" data-air="open" data-heat="idle" data-light="on" aria-label="Pip’s interactive factory floor">
 <div class="instrument-top"><span><i aria-hidden="true"></i> ZERO / FACTORY FLOOR</span><span class="console-status">PLAY MODE <b>●</b></span></div>
 <svg id="factory-floor" class="factory-art" viewBox="0 0 192 112" role="img" aria-label="Pixel factory with three equipment bays and Pip, the maintenance robot. Concept illustration, not measured data." shape-rendering="crispEdges">
 <defs>
  <pattern id="px-grid" width="8" height="8" patternUnits="userSpaceOnUse"><rect width="8" height="8" fill="#252d7e"/><path d="M8 0H0V8" fill="none" stroke="#3d4798" stroke-width=".5"/></pattern>
  <pattern id="px-tile" width="4" height="4" patternUnits="userSpaceOnUse"><rect width="4" height="4" fill="#30398d"/><rect width="2" height="2" fill="#394499"/><rect x="2" y="2" width="2" height="2" fill="#394499"/></pattern>
  <pattern id="px-hazard" width="8" height="4" patternUnits="userSpaceOnUse"><rect width="8" height="4" fill="#192047"/><path d="M0 4H3L7 0H4Z" fill="#ffa36b"/></pattern>
 </defs>
 <rect width="192" height="112" fill="url(#px-grid)"/>
 <!-- Distant factory skyline, stepped clouds and stars. -->
 <g fill="#4653a4"><path d="M0 25H13V15H18V25H31V14H42V25H54V17H60V25H76V8H83V25H98V18H109V25H121V13H130V25H144V17H157V25H169V9H176V25H192V35H0Z"/><path d="M17 5H29V8H37V11H17ZM106 4H119V7H123V10H102V7H106Z"/></g>
 <g fill="#6e7de1"><rect x="5" y="5" width="2" height="2"/><rect x="49" y="7" width="2" height="2"/><rect x="91" y="3" width="2" height="2"/><rect x="145" y="6" width="2" height="2"/><rect x="184" y="3" width="2" height="2"/></g>
 <!-- Factory floor: exterior shell and modular equipment bays. -->
 <path d="M5 30H187V99H5Z" fill="#141936"/>
 <rect x="8" y="27" width="176" height="67" fill="#8991db"/>
 <rect x="10" y="30" width="172" height="58" fill="#3d469e"/>
 <rect x="10" y="78" width="172" height="16" fill="url(#px-tile)"/>
 <rect x="8" y="94" width="176" height="3" fill="#5d68c1"/>
 <rect x="8" y="97" width="176" height="3" fill="#191d40"/>
 <rect x="10" y="29" width="172" height="3" fill="url(#px-hazard)"/>
 <path d="M10 76H182V78H10ZM65 32H67V76H65ZM124 32H126V76H124Z" fill="#a2a9f0"/>
 <g fill="#2a337b"><rect x="14" y="34" width="48" height="12"/><rect x="70" y="34" width="50" height="12"/><rect x="129" y="34" width="49" height="12"/></g>
 <g fill="#6575ce"><rect x="17" y="37" width="12" height="6"/><rect x="31" y="37" width="12" height="6"/><rect x="45" y="37" width="14" height="6"/><rect x="73" y="37" width="20" height="6"/><rect x="95" y="37" width="22" height="6"/><rect x="132" y="37" width="18" height="6"/><rect x="152" y="37" width="23" height="6"/></g>
 <!-- Air: pixel tank, motor and pipe. -->
 <g class="pixel-station station-air" data-bay="air"><rect x="12" y="33" width="51" height="52" fill="transparent"/>
  <rect class="station-highlight" x="12" y="33" width="51" height="52" fill="none" stroke="#ffcf70" stroke-width="2"/>
  <path d="M17 73V61H20V57H49V60H53V72H49V75H20V73Z" fill="#171c40"/>
  <path d="M19 68V62H23V59H47V62H50V70H47V72H23V70H19Z" fill="#74d7d9"/>
  <rect x="24" y="61" width="21" height="2" fill="#bef5e7"/>
  <rect x="25" y="70" width="20" height="2" fill="#399ea9"/>
  <rect x="24" y="75" width="4" height="3" fill="#171c40"/><rect x="43" y="75" width="4" height="3" fill="#171c40"/>
  <rect x="27" y="49" width="15" height="9" fill="#171c40"/><rect x="29" y="50" width="11" height="7" fill="#ff7950"/>
  <path d="M31 51V56M34 51V56M37 51V56" stroke="#ffca9b"/>
  <path d="M43 53H54V41H61" fill="none" stroke="#efc27d" stroke-width="2"/>
  <rect x="15" y="49" width="5" height="5" fill="#ffcf70"/>
  <path d="M52 40H55V43H52Z" fill="#171c40"/>
  <g class="air-puff" fill="#d0fff5"><path d="M51 40H47V38H44V36H47V37H51Z"/><path d="M49 42H44V44H41V42H44V40H49Z"/><path d="M52 37H50V34H48V33H51V34H52Z"/></g>
  <g class="air-patch"><path d="M51 39H57V44H51Z" fill="#171c40"/><path d="M52 40H56V43H52Z" fill="#7ce1d3"/></g>
 </g>
 <!-- Heat: boiler, flue and fire window. -->
 <g class="pixel-station station-heat" data-bay="heat"><rect x="68" y="33" width="54" height="52" fill="transparent"/>
  <rect class="station-highlight" x="68" y="33" width="54" height="52" fill="none" stroke="#ffcf70" stroke-width="2"/>
  <path d="M80 77V53H83V49H108V53H111V77Z" fill="#161c40"/>
  <rect x="83" y="52" width="25" height="23" fill="#fd956b"/>
  <rect x="85" y="54" width="21" height="2" fill="#ffd4a8"/><rect x="83" y="72" width="25" height="3" fill="#c24d46"/>
  <rect x="89" y="60" width="12" height="9" fill="#39264f"/><g class="boiler-flame"><path d="M90 68V65H92V62H94V59H96V62H98V64H100V68Z" fill="#ff7950"/><path d="M93 68V65H95V63H96V66H98V68Z" fill="#ffe49a"/></g>
  <g class="boiler-steam" fill="#cdd9ff"><path d="M100 33H105V31H100ZM104 29H110V27H104ZM99 24H105V22H99Z"/></g>
  <rect x="99" y="36" width="7" height="13" fill="#171c40"/><rect x="101" y="36" width="3" height="13" fill="#f4ba81"/>
  <path d="M80 61H74V45H79" fill="none" stroke="#74d7d9" stroke-width="2"/>
  <rect x="112" y="58" width="3" height="9" fill="#fff3d9"/>
 </g>
 <!-- Lighting: two LED assemblies with a desk and switches. -->
 <g class="pixel-station station-light" data-bay="light"><rect x="127" y="33" width="53" height="52" fill="transparent"/>
  <rect class="station-highlight" x="127" y="33" width="53" height="52" fill="none" stroke="#ffcf70" stroke-width="2"/>
  <path d="M135 46H173V48H135ZM139 43H141V46H139ZM167 43H169V46H167Z" fill="#fff3d9"/>
  <path class="lamp-tube" d="M135 49H173V51H135Z" fill="#ffcf70"/>
  <path class="lamp-cone" d="M138 52H170L176 72H132Z" fill="#ffcf70" opacity=".26"/>
  <g class="lamp-glint" fill="#ffe4a1"><path d="M133 50H130V52H127V54H130V52H133ZM175 50H178V52H180V54H178V52H175Z"/></g>
  <rect x="135" y="67" width="34" height="3" fill="#151b3e"/>
  <path d="M137 70H140V78H137ZM165 70H168V78H165Z" fill="#151b3e"/>
  <rect x="145" y="58" width="13" height="9" fill="#141936"/><rect x="147" y="60" width="9" height="5" fill="#a3b4ff"/>
  <rect x="160" y="61" width="4" height="6" fill="#ff7950"/>
 </g>
 <!-- Powered bus with stepped pixel pulses -->
 <g fill="none" stroke="#141936" stroke-width="4"><path d="M18 87H174"/></g>
 <g fill="none" stroke="#ff925f" stroke-width="2"><path class="signal-line" d="M18 87H174"/></g>
 <g fill="#ffcf70"><rect class="pulse-pixel" x="34" y="85" width="4" height="4"/><rect class="pulse-pixel pulse-2" x="91" y="85" width="4" height="4"/><rect class="pulse-pixel pulse-3" x="150" y="85" width="4" height="4"/></g>
 <!-- A tiny field guide, not an AI agent: no data or chat is collected. -->
 <g class="pip-travel"><g class="pip-action">'''+sprite(BOT,79,79,1.2,'floor-bot')+'''
 <g class="pip-bubble">
 <path d="M97 74H115V85H103V89H100V85H97Z" fill="#171a39"/><rect x="99" y="76" width="14" height="7" fill="#fff3d9"/>
 <path class="pip-icon pip-hello" d="M101 79H103V81H101ZM105 79H107V81H105ZM109 79H111V81H109Z" fill="#454ba2"/>
 <path class="pip-icon pip-wrench" d="M104 77H106V79H108V77H110V81H107V82H105V84H102V82H104V80H103V78H104Z" fill="#277d84"/>
 <path class="pip-icon pip-fire" d="M102 82V80H104V78H105V76H107V79H109V81H110V83H102Z" fill="#d65737"/>
 <path class="pip-icon pip-bulb" d="M104 77H109V78H110V80H109V81H108V82H105V81H104V80H103V78H104ZM105 83H108V84H105Z" fill="#8f6612"/>
 </g></g></g>
 <g fill="#a7aef4"><rect x="8" y="104" width="14" height="2"/><rect x="24" y="104" width="2" height="2"/><rect x="166" y="104" width="18" height="2"/></g>
 </svg>
 <div class="station-board" hidden><p><b>Play the factory floor</b><span>Tap a station to toggle it</span></p><div class="station-links" role="group" aria-label="Factory station switches">'''+''.join(controls)+'''</div></div>
 <figcaption><b class="pip-label">PIP / 01</b><span class="pip-dialogue" role="status" aria-live="polite" aria-atomic="true">On shift. Can you spot the air leak?</span></figcaption>
 </figure>'''

def intro_mark():
    return '<svg viewBox="0 0 18 18" width="148" height="148" aria-hidden="true" shape-rendering="crispEdges">'+sprite(BOT,2,0,1,'opening-bolt')+'</svg>'


def pixel_leak():
    return """<svg class="pixel-evidence-art" viewBox="0 0 192 52" shape-rendering="crispEdges" role="img" aria-label="Illustrative pixel air compressor and compressed-air distribution pipe with a leak; not a measured diagram.">
    <defs><pattern id="leak-grid" width="8" height="8" patternUnits="userSpaceOnUse"><rect width="8" height="8" fill="#252d7e"/><path d="M8 0H0V8" fill="none" stroke="#414b9c" stroke-width=".5"/></pattern></defs>
    <rect width="192" height="52" fill="url(#leak-grid)"/>
    <rect x="4" y="43" width="184" height="3" fill="#7482d6"/><rect x="4" y="46" width="184" height="3" fill="#141936"/>
    <g><path d="M10 38V24H13V20H42V24H46V38H42V42H13V38Z" fill="#141936"/><path d="M13 26H16V23H39V26H43V36H39V39H16V36H13Z" fill="#73d9d7"/><rect x="17" y="25" width="23" height="2" fill="#c5f6e7"/><rect x="18" y="39" width="4" height="4" fill="#141936"/><rect x="34" y="39" width="4" height="4" fill="#141936"/><rect x="20" y="12" width="15" height="9" fill="#141936"/><rect x="22" y="14" width="11" height="5" fill="#ff7950"/><path d="M25 14V19M29 14V19" stroke="#ffca9b"/></g>
    <path d="M45 28H55V13H88V17H97V13H150V30H178" fill="none" stroke="#141936" stroke-width="5"/>
    <path d="M45 28H55V13H88V17H97V13H150V30H178" fill="none" stroke="#b8c2ff" stroke-width="3"/>
    <path d="M90 15H95V20H90Z" fill="#ff7950"/><g fill="#ffcf70"><rect x="90" y="22" width="3" height="3"/><rect x="94" y="25" width="2" height="2"/><rect x="86" y="27" width="2" height="2"/><rect x="95" y="30" width="3" height="3"/></g>
    <rect x="76" y="6" width="32" height="31" fill="none" stroke="#ffcf70" stroke-dasharray="3 2" stroke-width="1"/>
    <path d="M108 10H126V5H143" fill="none" stroke="#ff7950" stroke-width="1"/>
    <g fill="#fff3d9" font-size="5" font-family="ui-monospace,monospace"><text x="145" y="7">AIR LEAK</text><text x="10" y="8">AIR COMPRESSOR</text><text x="111" y="40">DISTRIBUTION LINE</text></g></svg>"""
