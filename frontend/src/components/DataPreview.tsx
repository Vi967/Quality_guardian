import '../styles/DataPreview.css'

interface DataPreviewProps {
  data: any[]
  columns: string[]
  title?: string
}

const DataPreview = ({ data, columns, title = "Data Preview" }: DataPreviewProps) => {
  if (data.length === 0) return null

  return (
    <div className="data-preview card">
      <div className="preview-header">
        <h3>{title}</h3>
        <div className="preview-info">
          Showing {data.length} records
        </div>
      </div>

      <div className="preview-table-container">
        <table className="preview-table">
          <thead>
            <tr>
              <th className="row-number">#</th>
              {columns.map(column => (
                <th key={column}>
                  {column.replace(/_/g, ' ').toUpperCase()}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {data.map((row, index) => (
              <tr key={index}>
                <td className="row-number">{index + 1}</td>
                {columns.map(column => (
                  <td key={column} title={String(row[column] || '')}>
                    {row[column] || <span className="empty-cell">-</span>}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}

export default DataPreview