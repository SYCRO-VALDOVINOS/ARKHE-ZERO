export default function Verificar() {
  return (
    <main style={{padding: 24, fontFamily: 'sans-serif', maxWidth: 720, margin: '0 auto'}}>
      <h1>SYCRO-VALDOVINOS / ARKHE ZERO</h1>
      <p>Regla: Si no dice PASS con hash, no es verdad verificada.</p>
      <h2>Verificar legado</h2>
      <p>1. Pega el hash que te dieron al preservar.</p>
      <p>2. Si el hash coincide con la cadena, te sale PASS. Si no, FAIL.</p>
      <form action="/api/verificar" method="get">
        <input name="hash" placeholder="Pega tu hash aquí" style={{width: '100%', padding: 12}} />
        <button style={{marginTop: 12, padding: '12px 20px'}}>Verificar ahora</button>
      </form>
      <p style={{marginTop: 24}}>Fundador: Marco Antonio Rojas Valdovinos - marco.a.rojas.v@hotmail.com</p>
      <p>Web viva: sycro-valdovinos.vercel.app | Dominio pedido: sycro-valdovinos.is-a.dev PR #66948</p>
    </main>
  )
}
