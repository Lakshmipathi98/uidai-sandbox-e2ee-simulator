export function encryptInWorker(publicKeyPem, payload) {
  return new Promise((resolve, reject) => {
    const worker = new Worker(new URL('../workers/encryptionWorker.js', import.meta.url), { type: 'module' })
    worker.onmessage = (event) => {
      const { ok, encryptedData, error } = event.data
      worker.terminate()
      if (ok) {
        resolve(encryptedData)
      } else {
        reject(new Error(error || 'Encryption failed'))
      }
    }
    worker.onerror = (error) => {
      worker.terminate()
      reject(error)
    }
    worker.postMessage({ publicKeyPem, payload })
  })
}
