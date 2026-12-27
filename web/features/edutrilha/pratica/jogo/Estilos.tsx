/** fork (EduTrilha): animações CSS do quiz gamificado (spec 20261227-1343). Sem biblioteca; respeita "reduzir movimento". */

export function EstilosDoJogo() {
  return (
    <style>{`
@keyframes et-confete { 0% { transform: translate3d(0,-20px,0) rotate(0deg); opacity: 1 } 100% { transform: translate3d(var(--dx),105vh,0) rotate(var(--giro)); opacity: .9 } }
@keyframes et-pulo { 0% { transform: scale(.6); opacity: 0 } 60% { transform: scale(1.12); opacity: 1 } 100% { transform: scale(1) } }
@keyframes et-sobe { 0% { transform: translateY(14px); opacity: 0 } 100% { transform: translateY(0); opacity: 1 } }
@keyframes et-flutua { 0%,100% { transform: translateY(0) } 50% { transform: translateY(-6px) } }
@keyframes et-chama { 0%,100% { transform: scale(1) rotate(-3deg) } 50% { transform: scale(1.15) rotate(3deg) } }
@keyframes et-anda { 0% { transform: translateX(-40px) } 100% { transform: translateX(0) } }
@keyframes et-fumaca { 0% { transform: translate(0,0) scale(.6); opacity: .7 } 100% { transform: translate(-14px,-18px) scale(1.4); opacity: 0 } }
@keyframes et-giro { 0% { transform: rotate(0deg) } 100% { transform: rotate(360deg) } }
@keyframes et-decola { 0% { transform: translateY(10px) } 50% { transform: translateY(-8px) } 100% { transform: translateY(10px) } }
@keyframes et-bandeira { 0%,100% { transform: skewY(0deg) } 50% { transform: skewY(-8deg) } }
@keyframes et-traco { 0% { stroke-dashoffset: 300 } 100% { stroke-dashoffset: 0 } }
.et-pulo { animation: et-pulo .45s ease-out both }
.et-sobe { animation: et-sobe .4s ease-out both }
.et-flutua { animation: et-flutua 2.4s ease-in-out infinite }
.et-chama { animation: et-chama .6s ease-in-out infinite; display: inline-block; transform-origin: 50% 90% }
@media (prefers-reduced-motion: reduce) {
  .et-pulo, .et-sobe, .et-flutua, .et-chama, .et-anim, .et-anim * { animation: none !important; transition: none !important }
}
`}</style>
  );
}
