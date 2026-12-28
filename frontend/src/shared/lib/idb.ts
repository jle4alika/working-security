const DB_NAME = 'working-security'
const DB_VERSION = 1

export const IDB_STORES = {
  auditDrafts: 'audit_drafts',
  auditServerMap: 'audit_server_map',
} as const

export type IdbStoreName = (typeof IDB_STORES)[keyof typeof IDB_STORES]

function requestToPromise<T>(request: IDBRequest<T>): Promise<T> {
  return new Promise((resolve, reject) => {
    request.onsuccess = () => resolve(request.result)
    request.onerror = () => reject(request.error ?? new Error('Не удалось прочитать данные на устройстве'))
  })
}

let dbPromise: Promise<IDBDatabase> | null = null

export function openAppDb(): Promise<IDBDatabase> {
  if (!dbPromise) {
    dbPromise = new Promise((resolve, reject) => {
      const request = indexedDB.open(DB_NAME, DB_VERSION)
      request.onupgradeneeded = () => {
        const db = request.result
        if (!db.objectStoreNames.contains(IDB_STORES.auditDrafts)) {
          const drafts = db.createObjectStore(IDB_STORES.auditDrafts, { keyPath: 'id' })
          drafts.createIndex('orgId', 'orgId', { unique: false })
        }
        if (!db.objectStoreNames.contains(IDB_STORES.auditServerMap)) {
          db.createObjectStore(IDB_STORES.auditServerMap, { keyPath: 'id' })
        }
      }
      request.onsuccess = () => resolve(request.result)
      request.onerror = () => {
        dbPromise = null
        reject(request.error ?? new Error('Не удалось открыть локальное хранилище на устройстве'))
      }
    })
  }
  return dbPromise
}

export async function idbGetAll<T>(storeName: IdbStoreName): Promise<T[]> {
  const db = await openAppDb()
  const tx = db.transaction(storeName, 'readonly')
  const rows = await requestToPromise(tx.objectStore(storeName).getAll())
  return Array.isArray(rows) ? (rows as T[]) : []
}

export async function idbGet<T>(storeName: IdbStoreName, key: string): Promise<T | undefined> {
  const db = await openAppDb()
  const tx = db.transaction(storeName, 'readonly')
  const row = await requestToPromise(tx.objectStore(storeName).get(key))
  return row as T | undefined
}

export async function idbPut<T>(storeName: IdbStoreName, value: T): Promise<void> {
  const db = await openAppDb()
  const tx = db.transaction(storeName, 'readwrite')
  await requestToPromise(tx.objectStore(storeName).put(value))
}

export async function idbDelete(storeName: IdbStoreName, key: string): Promise<void> {
  const db = await openAppDb()
  const tx = db.transaction(storeName, 'readwrite')
  await requestToPromise(tx.objectStore(storeName).delete(key))
}
