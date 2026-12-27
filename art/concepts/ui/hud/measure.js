// part of the screen the UI covers, on a 5 px net
window.covered=()=>{const boxes=[...document.querySelectorAll('.solid')].map(e=>[e.getBoundingClientRect(),e.classList.contains('oval')]);let n=0
 for(let y=2;y<1080;y+=5)for(let x=2;x<1920;x+=5)if(boxes.some(([r,o])=>o?((x-r.x-r.width/2)/(r.width/2))**2+((y-r.y-r.height/2)/(r.height/2))**2<1:x>=r.x&&x<r.right&&y>=r.y&&y<r.bottom))n++
 return n/(384*216)*100}
window.spill=()=>[...document.querySelectorAll('.in,.well,.card .t,.stats')].filter(e=>e.scrollHeight>e.clientHeight+1||e.scrollWidth>e.clientWidth+1).map(e=>e.textContent.slice(0,30)+` ${e.scrollWidth}x${e.scrollHeight} in ${e.clientWidth}x${e.clientHeight}`)
