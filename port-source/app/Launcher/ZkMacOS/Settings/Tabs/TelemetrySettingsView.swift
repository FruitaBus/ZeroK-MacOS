import SwiftUI

struct TelemetrySettingsView: View {
    @EnvironmentObject private var launcher: GraphicalLauncher

    var body: some View {
        Form {
            Section("Privacy") {
                Text("Automatic diagnostic uploads are disabled in FRUIT.")
                Text("You can report bugs manually on GitHub. Review any information before submitting it.")
                    .font(.caption)
                    .foregroundStyle(.secondary)
            }

            Section {
                Button("Report a Bug…", action: launcher.reportBug)
                    .frame(maxWidth: .infinity, alignment: .trailing)
            }
        }
        .formStyle(.grouped)
    }
}
