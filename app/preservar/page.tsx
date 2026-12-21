export default function Preservar() {
  return (
    <main style={{padding: 24, fontFamily: 'sans-serif', maxWidth: 720, margin: '0 auto'}}>
      <h1>Preservar legado - Nivel 3, solo humano</h1>
      <p>Tú pones el 51. La IA solo ayuda con el 49, nunca decide sola.</p>
      <form>
        <input placeholder="Título: Ej. Acta fundacional de mi empresa" style={{width: '100%', padding: 12, marginBottom: 12}} />
        <textarea placeholder="Contenido: Tu memoria, tu historia, tu legado" style={{width: '100%', padding: 12, height: 120}} />
        <input placeholder="Autor humano: Tu nombre real" style={{width: '100%', padding: 12, marginTop: 12}} />
        <button style={{marginTop: 12, padding: '12px 20px', background: '#000', color: '#fff'}}>Firmar y preservar - Me hago responsable</button>
      </form>
      <p style={{marginTop: 16}}>Al firmar, aceptas que tu nombre queda ligado a este hash. Sin anonimato para mentir.</p>
    </main>
  )
}
