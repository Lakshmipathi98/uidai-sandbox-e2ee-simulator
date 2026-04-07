async function importRsaPublicKey(pem) {
  const base64 = pem.replace('-----BEGIN PUBLIC KEY-----', '').replace('-----END PUBLIC KEY-----', '').replace(/\s+/g, '')
  const binary = atob(base64)
  const bytes = new Uint8Array(binary.length)
  for (let i = 0; i < binary.length; i += 1) {
    bytes[i] = binary.charCodeAt(i)
  }

  return crypto.subtle.importKey(
    'spki',
    bytes.buffer,
    { name: 'RSA-OAEP', hash: 'SHA-256' },
    false,
    ['encrypt']
  )
}

self.onmessage = async (event) => {
  const { publicKeyPem, payload } = event.data
  try {
    const key = await importRsaPublicKey(publicKeyPem)
    const encoded = new TextEncoder().encode(JSON.stringify(payload))
    const encrypted = await crypto.subtle.encrypt({ name: 'RSA-OAEP' }, key, encoded)
    const bytes = new Uint8Array(encrypted)
    let binary = ''
    bytes.forEach((byte) => { binary += String.fromCharCode(byte) })
    const base64 = btoa(binary)
    self.postMessage({ ok: true, encryptedData: base64 })
  } catch (error) {
    self.postMessage({ ok: false, error: error.message || 'Encryption failed' })
  }
}
