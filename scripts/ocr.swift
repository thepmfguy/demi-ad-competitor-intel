// OCR helper using macOS Vision. Reads image paths as arguments, prints one
// JSON object per line: {"path": "...", "text": "..."}.
// Usage: swift scripts/ocr.swift img1.jpg img2.jpg ...
import Foundation
import Vision
import CoreGraphics
import ImageIO

func emit(_ path: String, _ text: String) {
    let obj: [String: String] = ["path": path, "text": text]
    if let data = try? JSONSerialization.data(withJSONObject: obj),
       let s = String(data: data, encoding: .utf8) {
        print(s)
    }
}

for path in CommandLine.arguments.dropFirst() {
    let url = URL(fileURLWithPath: path)
    guard let src = CGImageSourceCreateWithURL(url as CFURL, nil),
          let cg = CGImageSourceCreateImageAtIndex(src, 0, nil) else {
        emit(path, ""); continue
    }
    let req = VNRecognizeTextRequest()
    req.recognitionLevel = .accurate
    req.usesLanguageCorrection = true
    let handler = VNImageRequestHandler(cgImage: cg, options: [:])
    try? handler.perform([req])
    let text = (req.results ?? [])
        .compactMap { $0.topCandidates(1).first?.string }
        .joined(separator: " ")
    emit(path, text)
}
