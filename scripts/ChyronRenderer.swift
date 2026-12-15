import AppKit
import Foundation
import SwiftUI

struct ChyronSpec: Decodable {
    let index: Int
    let tab: String
    let headline: String
    let isAlert: Bool
}

struct RenderJob: Decodable {
    let outDir: String
    let logoPath: String
    let specs: [ChyronSpec]
}

struct ChyronView: View {
    let spec: ChyronSpec
    let logo: NSImage?

    var body: some View {
        VStack(spacing: 0) {
            // Top-right macOS 26.2 Liquid Glass network + voice credit pill
            HStack {
                Spacer()
                Text("AI IT NEWS  •  LIVE DATA  •  VOICE: FIRESHIP")
                    .font(.system(size: 16, weight: .semibold, design: .default))
                    .tracking(0.8)
                    .foregroundStyle(.white.opacity(0.96))
                    .shadow(color: .black.opacity(0.35), radius: 4, y: 1)
                    .padding(.horizontal, 22)
                    .padding(.vertical, 10)
                    .background(
                        Capsule()
                            .fill(
                                LinearGradient(
                                    colors: [.white.opacity(0.22), .white.opacity(0.08)],
                                    startPoint: .top,
                                    endPoint: .bottom
                                )
                            )
                            .overlay(
                                Capsule()
                                    .strokeBorder(
                                        LinearGradient(
                                            colors: [.white.opacity(0.78), .white.opacity(0.14), .white.opacity(0.42)],
                                            startPoint: .topLeading,
                                            endPoint: .bottomTrailing
                                        ),
                                        lineWidth: 1.25
                                    )
                            )
                    )
                    .shadow(color: .black.opacity(0.22), radius: 16, y: 6)
            }
            .frame(width: 1368)
            .padding(.top, 34)

            Spacer()

            // Lower-third Apple HIG aligned stack
            VStack(alignment: .leading, spacing: 10) {
                Text(spec.tab)
                    .font(.system(size: 18, weight: .bold, design: .default))
                    .tracking(0.8)
                    .foregroundStyle(.white)
                    .padding(.horizontal, 22)
                    .padding(.vertical, 9)
                    .background(
                        Capsule()
                            .fill(
                                LinearGradient(
                                    colors: spec.isAlert
                                        ? [Color(red: 0.92, green: 0.14, blue: 0.22).opacity(0.88), Color(red: 0.68, green: 0.06, blue: 0.12).opacity(0.85)]
                                        : [Color(red: 0.04, green: 0.52, blue: 1.00).opacity(0.88), Color(red: 0.00, green: 0.34, blue: 0.78).opacity(0.85)],
                                    startPoint: .topLeading,
                                    endPoint: .bottomTrailing
                                )
                            )
                            .overlay(
                                Capsule()
                                    .strokeBorder(
                                        LinearGradient(
                                            colors: [.white.opacity(0.68), .white.opacity(0.14)],
                                            startPoint: .topLeading,
                                            endPoint: .bottomTrailing
                                        ),
                                        lineWidth: 1.25
                                    )
                            )
                    )
                    .shadow(color: .black.opacity(0.24), radius: 14, y: 5)

                // Main lower-third macOS 26.2 translucent Liquid Glass bar
                HStack(spacing: 24) {
                    Text(spec.headline)
                        .font(.system(size: 31, weight: .bold, design: .default))
                        .tracking(-0.4)
                        .foregroundStyle(Color(red: 0.07, green: 0.08, blue: 0.11))
                        .lineLimit(1)
                        .minimumScaleFactor(0.75)

                    Spacer(minLength: 16)

                    Rectangle()
                        .fill(Color.black.opacity(0.12))
                        .frame(width: 1.5, height: 50)

                    HStack(spacing: 10) {
                        if let logo {
                            Image(nsImage: logo)
                                .resizable()
                                .interpolation(.high)
                                .aspectRatio(contentMode: .fit)
                                .frame(height: 54)
                        }
                        Text("VALREND")
                            .font(.system(size: 23, weight: .heavy, design: .default))
                            .tracking(0.6)
                            .foregroundStyle(
                                LinearGradient(
                                    colors: [Color(red: 0.04, green: 0.38, blue: 0.85), Color(red: 0.02, green: 0.22, blue: 0.55)],
                                    startPoint: .top,
                                    endPoint: .bottom
                                )
                            )
                    }
                    .padding(.trailing, 4)
                }
                .padding(.horizontal, 28)
                .frame(width: 1368, height: 94)
                .background(
                    RoundedRectangle(cornerRadius: 22, style: .continuous)
                        .fill(
                            LinearGradient(
                                colors: [
                                    Color.white.opacity(0.82),
                                    Color(red: 0.92, green: 0.95, blue: 0.99).opacity(0.74)
                                ],
                                startPoint: .top,
                                endPoint: .bottom
                            )
                        )
                        .overlay(
                            RoundedRectangle(cornerRadius: 22, style: .continuous)
                                .strokeBorder(
                                    LinearGradient(
                                        colors: [.white.opacity(0.92), .white.opacity(0.28), .white.opacity(0.60)],
                                        startPoint: .topLeading,
                                        endPoint: .bottomTrailing
                                    ),
                                    lineWidth: 1.5
                                )
                        )
                )
                .shadow(color: .black.opacity(0.30), radius: 26, y: 12)
            }
            .frame(width: 1368, alignment: .leading)
            .padding(.bottom, 34)
        }
        .frame(width: 1440, height: 1080)
    }
}

@main
struct ChyronRendererApp {
    static func main() {
        let jobs: [RenderJob]
        if CommandLine.arguments.count >= 2 {
            let jobPath = URL(fileURLWithPath: CommandLine.arguments[1])
            let data = try! Data(contentsOf: jobPath)
            jobs = try! JSONDecoder().decode([RenderJob].self, from: data)
        } else {
            let outDir = "/Users/pavankumars/.gemini/antigravity/scratch/it-roast-news/output/assets"
            jobs = [
                RenderJob(
                    outDir: outDir,
                    logoPath: "\(outDir)/valrend_logo_clean.png",
                    specs: [
                        ChyronSpec(index: 1, tab: "BREAKING NEWS", headline: "APPLE GHOSTED RESEARCHER OVER iOS ZERO-DAY", isAlert: true),
                        ChyronSpec(index: 2, tab: "GITHUB DROP", headline: "LOSTFNM/HOTD0G RELEASED PUBLICLY ON GITHUB", isAlert: false),
                        ChyronSpec(index: 3, tab: "SANDBOX ESCAPE", headline: "AFFECTS iOS 15.0 ALL THE WAY TO 27.3 RC", isAlert: true),
                        ChyronSpec(index: 4, tab: "THE EXPLOIT", headline: "SIRI ACTIONS CHAINED WITH PHOTOSFILEPROVIDER", isAlert: false),
                        ChyronSpec(index: 5, tab: "DATA EXPOSED", headline: "READ & WRITE MOBILE CONTAINERS, MEDIA, LIBRARY", isAlert: true),
                        ChyronSpec(index: 6, tab: "AI IT NEWS", headline: "SIRI HANDED OVER THE KEYS FOR A HOTDOG", isAlert: false),
                    ]
                )
            ]
        }

        for job in jobs {
            let outDir = URL(fileURLWithPath: job.outDir, isDirectory: true)
            try? FileManager.default.createDirectory(at: outDir, withIntermediateDirectories: true)
            let logo = NSImage(contentsOfFile: job.logoPath)

            for spec in job.specs {
                let renderer = ImageRenderer(content: ChyronView(spec: spec, logo: logo))
                renderer.scale = 1.0
                renderer.isOpaque = false
                guard let cgImg = renderer.cgImage else {
                    fputs("Failed to render chyron \(spec.index)\n", stderr)
                    exit(1)
                }
                let rep = NSBitmapImageRep(cgImage: cgImg)
                guard let png = rep.representation(using: .png, properties: [:]) else {
                    fputs("Failed to encode PNG \(spec.index)\n", stderr)
                    exit(1)
                }
                let path = outDir.appendingPathComponent("swift_chyron_\(spec.index).png")
                try! png.write(to: path)
                print("Rendered \(path.path) (\(cgImg.width)x\(cgImg.height))")
            }
        }
    }
}
