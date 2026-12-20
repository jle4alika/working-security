export type Department = {
  id: string
  name: string
}

export type DepartmentBody = {
  name: string
}

export type DepartmentPatchBody = {
  name?: string | null
}